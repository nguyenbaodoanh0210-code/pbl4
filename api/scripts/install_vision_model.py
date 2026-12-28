"""Install a Colab-trained 6-class vision model bundle into api/ml_models/ safely."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ML_DIR = ROOT / "ml_models"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path, help="Path to pbl4_vision_6class_results.zip downloaded from Colab")
    parser.add_argument(
        "--model",
        choices=["mobilenetv2", "cnn"],
        default="mobilenetv2",
        help="Which trained model inside the results zip to activate (default: mobilenetv2)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate bundle only without overwriting active model")
    args = parser.parse_args()

    if not args.bundle.is_file():
        raise FileNotFoundError(f"Bundle not found: {args.bundle}")

    with tempfile.TemporaryDirectory(prefix="pbl4-vision-install-") as tmp:
        tmp_dir = Path(tmp)
        with zipfile.ZipFile(args.bundle) as zf:
            names = zf.namelist()
            prefix = f"{args.model}/"
            required = {f"{prefix}model.keras", f"{prefix}metadata.json", f"{prefix}class_names.json"}
            missing = required - set(names)
            if missing:
                raise ValueError(f"Missing files in zip for model '{args.model}': {sorted(missing)}")
            optional_tflite = f"{prefix}model.tflite"
            to_extract = set(required)
            if optional_tflite in names:
                to_extract.add(optional_tflite)
            for member in to_extract:
                target = tmp_dir / Path(member).name
                target.write_bytes(zf.read(member))

        model_file = tmp_dir / "model.keras"
        tflite_file = tmp_dir / "model.tflite"
        meta_file = tmp_dir / "metadata.json"
        classes_file = tmp_dir / "class_names.json"

        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        classes = json.loads(classes_file.read_text(encoding="utf-8"))
        actual_sha = hashlib.sha256(model_file.read_bytes()).hexdigest()
        if meta.get("model_sha256") != actual_sha:
            raise ValueError("model.keras SHA256 does not match metadata.json")
        if tflite_file.is_file() and meta.get("tflite_sha256"):
            actual_tfl_sha = hashlib.sha256(tflite_file.read_bytes()).hexdigest()
            if meta["tflite_sha256"] != actual_tfl_sha:
                raise ValueError("model.tflite SHA256 does not match metadata.json")
        if meta.get("class_names") != classes or "no_leaf" not in classes:
            raise ValueError("Invalid metadata/class_names contract (missing no_leaf)")

        test_eval = meta.get("evaluation", {}).get("test", {})
        print(f"Validated {args.model}: classes={classes}")
        print(
            "Test metrics: "
            f"accuracy={test_eval.get('accuracy'):.4f}, "
            f"macro_f1={test_eval.get('macro_f1'):.4f}, "
            f"presence_bal_acc={test_eval.get('presence_balanced_accuracy'):.4f}, "
            f"disease_acc_on_leaves={test_eval.get('disease_accuracy_on_leaf_images'):.4f}"
        )

        if args.dry_run:
            print("Dry-run succeeded. Active model was not modified.")
            return

        backup_name = "backup_before_multicrop" if len(classes) > 6 else "backup_before_6class"
        backup_dir = ML_DIR / "vision_runs" / backup_name
        backup_dir.mkdir(parents=True, exist_ok=True)
        for name in (
            "plant_disease_model.keras",
            "plant_disease_model.tflite",
            "plant_disease_model_metadata.json",
            "plant_disease_class_names.json",
        ):
            src = ML_DIR / name
            if src.is_file() and not (backup_dir / name).exists():
                shutil.copy2(src, backup_dir / name)

        shutil.copy2(model_file, ML_DIR / "plant_disease_model.keras")
        if tflite_file.is_file():
            shutil.copy2(tflite_file, ML_DIR / "plant_disease_model.tflite")
        shutil.copy2(meta_file, ML_DIR / "plant_disease_model_metadata.json")
        shutil.copy2(classes_file, ML_DIR / "plant_disease_class_names.json")
        print(f"Installed {len(classes)}-class {args.model} as active API model in {ML_DIR}")
        print(f"Previous backup kept at {backup_dir}")


if __name__ == "__main__":
    main()
