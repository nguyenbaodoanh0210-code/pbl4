"""Train CNN and fine-tune supplied MobileNetV2 on the SAME audited six-class split.

Never rewrites the supplied weights or changes the API's active model. Model
selection/early stopping use validation only; test is evaluated once at the end.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "2")
os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parents[1]


def validate_manifest(manifest):
    labels = manifest["class_names"]
    if len(labels) != len(set(labels)) or "no_leaf" not in labels:
        raise ValueError("Unique class names including no_leaf are required")
    seen = {}
    for row in manifest["records"]:
        if row["label"] not in labels or row["split"] not in {"train", "val", "test"}:
            raise ValueError("Invalid manifest label/split")
        for key in ("sha256", "pixel_sha256", "group_id"):
            identity = (key, row[key])
            if identity in seen:
                raise ValueError(f"Duplicate image/group in manifest: {row['path']}")
            seen[identity] = row["split"]
    for split in ("train", "val", "test"):
        if {r["label"] for r in manifest["records"] if r["split"] == split} != set(labels):
            raise ValueError(f"Missing classes in {split}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=["cnn", "mobilenetv2"], required=True)
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/vision_external/prepared/manifest.json")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-model", type=Path, default=ROOT / "ml_models/plant_disease_model.keras")
    parser.add_argument("--backbone", choices=["supplied", "imagenet"], default="supplied")
    parser.add_argument("--epochs", type=int, default=35)
    parser.add_argument("--head-epochs", type=int, default=40)
    parser.add_argument("--fine-tune-epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--export-tflite", action="store_true", default=False,
                        help="Also export Float32 TFLite model and verify parity against Keras")
    args = parser.parse_args()
    if min(args.epochs, args.head_epochs, args.fine_tune_epochs, args.batch_size) < 1:
        parser.error("Epochs and batch size must be positive")
    output = args.output / args.model
    if output.exists():
        raise ValueError(f"Output exists; use a new run folder: {output}")
    output.mkdir(parents=True)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    validate_manifest(manifest)
    classes = manifest["class_names"]
    rows = manifest["records"]
    # A stale or modified dataset cannot silently produce a report for old hashes.
    for row in rows:
        if hashlib.sha256((ROOT / row["path"]).read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Dataset changed: {row['path']}")
    import numpy as np
    import tensorflow as tf
    from sklearn.metrics import classification_report, confusion_matrix, balanced_accuracy_score
    tf.keras.utils.set_random_seed(42)
    size = 160 if args.model == "cnn" else 224
    split_rows = {s: [r for r in rows if r["split"] == s] for s in ("train", "val", "test")}
    y = {s: np.array([classes.index(r["label"]) for r in rr]) for s, rr in split_rows.items()}
    options = tf.data.Options()
    options.threading.private_threadpool_size = 2
    options.threading.max_intra_op_parallelism = 2

    def dataset(split, training=False):
        paths = [str(ROOT / r["path"]) for r in split_rows[split]]
        ds = tf.data.Dataset.from_tensor_slices((paths, y[split]))
        if training:
            ds = ds.shuffle(len(paths), seed=42)
        def decode(path, label):
            im = tf.io.decode_image(tf.io.read_file(path), channels=3, expand_animations=False)
            im = tf.ensure_shape(im, [None, None, 3])
            return tf.image.resize(im, (size, size), antialias=True), label
        return ds.map(decode, num_parallel_calls=2).batch(args.batch_size).prefetch(1).with_options(options)

    def features_ds(x, labels, training=False):
        ds = tf.data.Dataset.from_tensor_slices((x, labels))
        if training:
            ds = ds.shuffle(len(labels), seed=42)
        return ds.batch(32).with_options(options)

    def compile_model(model, rate):
        model.compile(optimizer=tf.keras.optimizers.Adam(rate), loss="sparse_categorical_crossentropy", metrics=["accuracy"])

    def callbacks(patience=6):
        return [tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=patience, restore_best_weights=True),
                tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=.5, patience=3, min_lr=1e-7)]

    counts = Counter(y["train"].tolist())
    weights = {k: len(y["train"]) / (len(classes) * v) for k, v in counts.items()}
    augment = tf.keras.Sequential([tf.keras.layers.RandomFlip("horizontal"),
                                  tf.keras.layers.RandomRotation(.08), tf.keras.layers.RandomZoom(.1)], name="train_augmentation")
    inputs = tf.keras.Input((size, size, 3), name="rgb_0_255")
    history = {}
    source_hash = None
    is_lettuce_only = all(c == "no_leaf" or c.startswith("lettuce_") for c in classes)
    is_multicrop = any("lettuce" in c for c in classes) and not is_lettuce_only
    model_prefix = "smartgarden_lettuce" if is_lettuce_only else ("smartgarden_multicrop" if is_multicrop else "chili_presence")
    head_layer_name = "lettuce_eight_classes" if is_lettuce_only else ("multicrop_classes" if is_multicrop else "chili_six_classes")
    if args.model == "cnn":
        x = tf.keras.layers.Rescaling(1 / 255.)(augment(inputs))
        for filters in (32, 64, 128):
            x = tf.keras.layers.Conv2D(filters, 3, padding="same", activation="relu")(x)
            x = tf.keras.layers.MaxPooling2D()(x)
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        x = tf.keras.layers.Dense(128, activation="relu")(x)
        x = tf.keras.layers.Dropout(.35)(x)
        model = tf.keras.Model(inputs, tf.keras.layers.Dense(len(classes), activation="softmax", name=head_layer_name)(x), name=f"{model_prefix}_cnn_v2")
        compile_model(model, .001)
        history["train"] = model.fit(dataset("train", True), validation_data=dataset("val"), epochs=args.epochs,
                                      class_weight=weights, callbacks=callbacks(), verbose=2).history
    else:
        if args.backbone == "imagenet":
            source_hash = "keras_applications_mobilenetv2_imagenet"
            backbone = tf.keras.applications.MobileNetV2(
                input_shape=(224, 224, 3), include_top=False, weights="imagenet"
            )
        else:
            source_hash = hashlib.sha256(args.source_model.read_bytes()).hexdigest()
            supplied = tf.keras.models.load_model(args.source_model, compile=False, safe_mode=True)
            backbones = [l for l in supplied.layers if isinstance(l, tf.keras.Model) and "mobilenetv2" in l.name.lower()]
            if len(backbones) != 1 or supplied.input_shape[1:] != (224, 224, 3):
                raise ValueError("Supplied model is not the expected MobileNetV2 backbone")
            backbone = backbones[0]
        backbone.trainable = False
        # Discard ALL supplied classification layers and old labels.
        head = tf.keras.Sequential([tf.keras.Input((1280,)), tf.keras.layers.Dropout(.3),
                                    tf.keras.layers.Dense(len(classes), activation="softmax", name=head_layer_name)], name="new_classifier")
        x = tf.keras.layers.Rescaling(1 / 127.5, offset=-1)(augment(inputs))
        features = tf.keras.layers.GlobalAveragePooling2D()(backbone(x, training=False))
        extractor = tf.keras.Model(inputs, features)
        model = tf.keras.Model(inputs, head(features), name=f"{model_prefix}_mobilenetv2_v2")
        # Cached frozen features: originals + two stochastic training-only views.
        print("Extracting frozen MobileNetV2 features (train augmentation only)", flush=True)
        tx, ty = [], []
        for view in range(3):
            for images, labels in dataset("train"):
                tx.append(extractor(images, training=view > 0).numpy())
                ty.append(labels.numpy())
        vx = np.concatenate([extractor(images, training=False).numpy() for images, _ in dataset("val")])
        compile_model(head, .001)
        history["head"] = head.fit(features_ds(np.concatenate(tx), np.concatenate(ty), True),
                                  validation_data=features_ds(vx, y["val"]), epochs=args.head_epochs,
                                  class_weight=weights, callbacks=callbacks(), verbose=2).history
        del tx, ty, vx
        compile_model(model, 1e-5)
        head_val_loss = float(model.evaluate(dataset("val"), verbose=0)[0])
        model.save(output / "head_checkpoint.keras")
        backbone.trainable = True
        for index, layer in enumerate(backbone.layers):
            layer.trainable = index >= len(backbone.layers) - 30 and not isinstance(layer, tf.keras.layers.BatchNormalization)
        compile_model(model, 1e-5)  # Recompile after changing trainable flags.
        print("Fine-tuning final 30 backbone layers; BatchNorm frozen", flush=True)
        history["fine_tune"] = model.fit(dataset("train", True), validation_data=dataset("val"),
                                         epochs=args.fine_tune_epochs, class_weight=weights,
                                         callbacks=callbacks(4), verbose=2).history
        fine_val_loss = float(model.evaluate(dataset("val"), verbose=0)[0])
        if fine_val_loss > head_val_loss:
            model = tf.keras.models.load_model(output / "head_checkpoint.keras", compile=False)
            history["selected_stage"] = "head (fine-tune did not improve validation loss)"
        else:
            history["selected_stage"] = "fine_tune"
        (output / "head_checkpoint.keras").unlink()
    # Export without optimizer slots; retain embedded normalization and label contract.
    exported = tf.keras.Model(model.inputs, model.outputs, name=model.name)
    model_path = output / "model.keras"
    exported.save(model_path)

    tflite_sha256 = None
    tflite_max_diff = None
    if args.export_tflite:
        tflite_path = output / "model.tflite"
        converter = tf.lite.TFLiteConverter.from_keras_model(exported)
        tflite_bytes = converter.convert()
        tflite_path.write_bytes(tflite_bytes)
        tflite_sha256 = hashlib.sha256(tflite_bytes).hexdigest()
        # Verify numerical parity between .keras and .tflite on first test batch
        interp = tf.lite.Interpreter(model_path=str(tflite_path))
        interp.allocate_tensors()
        in_idx = interp.get_input_details()[0]["index"]
        out_idx = interp.get_output_details()[0]["index"]
        diffs = []
        for batch_images, _ in dataset("test").take(1):
            keras_probs = exported(batch_images, training=False).numpy()
            for sample_i in range(min(len(keras_probs), 8)):
                interp.set_tensor(in_idx, batch_images[sample_i : sample_i + 1].numpy().astype(np.float32))
                interp.invoke()
                tfl_prob = interp.get_tensor(out_idx)[0]
                diffs.append(float(np.max(np.abs(keras_probs[sample_i] - tfl_prob))))
        tflite_max_diff = max(diffs) if diffs else 0.0
        print(f"Exported TFLite: {tflite_path} ({len(tflite_bytes)/(1024*1024):.2f} MB, max_diff={tflite_max_diff:.7f})", flush=True)

    evaluations = {}
    predictions = {}
    for split in ("val", "test"):
        probs = np.concatenate([exported(images, training=False).numpy() for images, _ in dataset(split)])
        pred = probs.argmax(axis=1)
        truth = y[split]
        no_leaf = classes.index("no_leaf")
        leaf_truth, leaf_pred = truth != no_leaf, pred != no_leaf
        leaf_only = truth != no_leaf
        eval_entry = {
            "accuracy": float(np.mean(pred == truth)),
            "macro_f1": float(classification_report(truth, pred, labels=list(range(len(classes))), output_dict=True, zero_division=0)["macro avg"]["f1-score"]),
            "classification_report": classification_report(truth, pred, labels=list(range(len(classes))), target_names=classes, output_dict=True, zero_division=0),
            "confusion_matrix": confusion_matrix(truth, pred, labels=list(range(len(classes)))).tolist(),
            "leaf_presence": classification_report(leaf_truth, leaf_pred, labels=[False, True], target_names=["no_leaf", "has_leaf"], output_dict=True, zero_division=0),
            "presence_balanced_accuracy": float(balanced_accuracy_score(leaf_truth, leaf_pred)),
            "disease_accuracy_on_leaf_images": float(np.mean(pred[leaf_only] == truth[leaf_only])),
        }
        if is_multicrop or is_lettuce_only:
            chili_mask = np.array([classes[t].startswith("chili_") for t in truth])
            lettuce_mask = np.array([classes[t].startswith("lettuce_") for t in truth])
            if chili_mask.any():
                eval_entry["chili_accuracy"] = float(np.mean(pred[chili_mask] == truth[chili_mask]))
            if lettuce_mask.any():
                eval_entry["lettuce_accuracy"] = float(np.mean(pred[lettuce_mask] == truth[lettuce_mask]))
        evaluations[split] = eval_entry
        predictions[split] = [{"path": row["path"], "true": row["label"], "predicted": classes[int(p)],
                               "scores": dict(zip(classes, map(float, scores)))} for row, p, scores in zip(split_rows[split], pred, probs)]
    metadata = {"model_name": model.name, "model_sha256": hashlib.sha256(model_path.read_bytes()).hexdigest(),
                "tflite_sha256": tflite_sha256, "tflite_max_abs_diff": tflite_max_diff,
                "class_names": classes, "class_groups": {c: "no_leaf" if c == "no_leaf" else "healthy" if "healthy" in c else "symptom" for c in classes},
                "image_size": size, "preprocessing": "tf_resize_bilinear_antialias_0_255", "supports_leaf_presence": True,
                "supports_multicrop": is_multicrop,
                "crop_scope": "lettuce" if is_lettuce_only else ("multicrop" if is_multicrop else "chili"),
                "source_weights_sha256": source_hash, "source_labels_reused": False,
                "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
                "trained_at_utc": datetime.now(timezone.utc).isoformat(), "seed": 42,
                "split_counts": {s: dict(Counter(r["label"] for r in rr)) for s, rr in split_rows.items()},
                "evaluation": evaluations, "history": history,
                "versions": {"tensorflow": tf.__version__, "numpy": np.__version__},
                "limitations": [
                    "Trained specifically on Lettuce (Lactuca sativa) 7 classes + no_leaf; independent field validation on ESP32-CAM captures is ongoing."
                    if is_lettuce_only else
                    "Experimental multi-crop dataset; independent field validation on ESP32-CAM captures is ongoing.",
                    "No-leaf backgrounds come from PlantVillage Background_without_leaves; real garden domain shift should be monitored.",
                    "Visual symptoms (e.g., bacterial vs septoria spots) should be corroborated with environmental sensors and direct leaf inspection.",
                ]}
    (output / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "class_names.json").write_text(json.dumps(classes, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "predictions.json").write_text(json.dumps(predictions, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({s: {k: v for k, v in e.items() if isinstance(v, float)} for s, e in evaluations.items()}, indent=2), flush=True)
    print(f"Saved {model_path}", flush=True)


if __name__ == "__main__":
    main()
