"""Package the audited 6-class vision dataset + training script into a single ZIP for Google Colab GPU."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=ROOT / "data/vision_external/prepared/manifest.json",
    )
    parser.add_argument(
        "--audit",
        type=Path,
        default=ROOT / "data/vision_external/prepared/audit.json",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data/vision_external/pbl4_colab_vision_bundle.zip",
    )
    parser.add_argument(
        "--include-source-model",
        action="store_true",
        default=True,
        help="Include plant_disease_model.keras so Colab can fine-tune either supplied or imagenet backbone.",
    )
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    records = manifest["records"]
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.write(args.manifest, "api/data/vision_external/prepared/manifest.json")
        if args.audit.is_file():
            zf.write(args.audit, "api/data/vision_external/prepared/audit.json")
        zf.write(ROOT / "scripts/train_leaf_models.py", "api/scripts/train_leaf_models.py")
        source_model = ROOT / "ml_models/plant_disease_model.keras"
        if args.include_source_model and source_model.is_file():
            zf.write(source_model, "api/ml_models/plant_disease_model.keras")

        for row in records:
            img_path = ROOT / row["path"]
            if not img_path.is_file():
                raise FileNotFoundError(f"Missing dataset image: {img_path}")
            digest = hashlib.sha256(img_path.read_bytes()).hexdigest()
            if digest != row["sha256"]:
                raise ValueError(f"SHA256 mismatch for {row['path']}")
            zf.write(img_path, f"api/{row['path']}")

    size_mb = args.output.stat().st_size / (1024 * 1024)
    print(f"Created Colab bundle: {args.output} ({size_mb:.2f} MB, {len(records)} audited images)")


if __name__ == "__main__":
    main()
