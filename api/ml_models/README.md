# Model artifacts

Image artifacts are consumed by `../app/ai/disease.py`:

- `plant_disease_model.keras` and `plant_disease_model.tflite` (8.55 MB) are the default 8-class Lettuce MobileNetV2 image classifiers (224×224: 7 lettuce health/disease classes + `no_leaf`), trained by `../scripts/train_leaf_models.py` on the audited dataset built by `../scripts/prepare_lettuce_dataset.py`.
- To select an alternative model, configure both `DISEASE_MODEL_PATH` and `DISEASE_METADATA_PATH` together.
- Neither image model requires pH, nitrogen, phosphorus, or potassium measurements.

The retired fertilizer models, their loader, training script, and training report have been removed. The old fertilizer endpoint returns HTTP 410 and cannot perform inference. `legacy/class_names_legacy.json` is an old image-label list, not a fertilizer model.
