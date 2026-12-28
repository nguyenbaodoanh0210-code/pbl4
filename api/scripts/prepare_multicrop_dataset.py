"""Audit chili + 7 lettuce classes (Kaggle + PlantWild + Roboflow) + no_leaf and build a leak-free 13-class manifest.

13 Classes:
- 5 Chili classes:
    chili_healthy, chili_leaf_curl, chili_leaf_spot, chili_whitefly, chili_yellowish
- 7 Lettuce classes (every single disease separated):
    lettuce_healthy, lettuce_bacterial, lettuce_downy_mildew, lettuce_powdery_mildew,
    lettuce_septoria_blight, lettuce_viral, lettuce_wilt_blight
- 1 Negative class:
    no_leaf (PlantVillage Background_without_leaves)

Deduplication (RGB pixel SHA-256 + 64-bit DCT perceptual hash, Hamming <= 4) runs BEFORE splitting,
quarantining any cross-class conflicts and guaranteeing 0% leakage across train/val/test.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.fft import dctn

ROOT = Path(__file__).resolve().parents[1]

LABELS = [
    "chili_healthy",
    "chili_leaf_curl",
    "chili_leaf_spot",
    "chili_whitefly",
    "chili_yellowish",
    "lettuce_healthy",
    "lettuce_bacterial",
    "lettuce_downy_mildew",
    "lettuce_powdery_mildew",
    "lettuce_septoria_blight",
    "lettuce_viral",
    "lettuce_wilt_blight",
    "no_leaf",
]

CHILI_MAP = {
    "healthy": "chili_healthy",
    "leaf curl": "chili_leaf_curl",
    "leaf spot": "chili_leaf_spot",
    "whitefly": "chili_whitefly",
    "yellowish": "chili_yellowish",
}

LETTUCE_UNHEALTHY_MAP = {
    "Bacterial": "lettuce_bacterial",
    "Downy_mildew_on_lettuce": "lettuce_downy_mildew",
    "Powdery_mildew_on_lettuce": "lettuce_powdery_mildew",
    "Septoria_blight_on_lettuce": "lettuce_septoria_blight",
    "Viral": "lettuce_viral",
    "Wilt_and_leaf_blight_on_lettuce": "lettuce_wilt_blight",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(path: Path) -> tuple[str, int]:
    with Image.open(path) as im:
        im.load()
        rgb = im.convert("RGB")
        if min(rgb.size) < 32:
            raise ValueError("Image smaller than 32 pixels")
        pixel_hash = hashlib.sha256(str(rgb.size).encode() + rgb.tobytes()).hexdigest()
        gray = np.asarray(rgb.resize((32, 32)).convert("L"), dtype=float)
        coefficients = dctn(gray, norm="ortho")[:8, :8].flatten()[1:]
        bits = coefficients > np.median(coefficients)
        phash = sum(int(bit) << i for i, bit in enumerate(bits))
        return pixel_hash, phash


def deduplicate(records: list[dict], distance: int = 4):
    """Connected perceptual groups cannot leak between training and evaluation."""
    parent = list(range(len(records)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    hashes = [int(r["phash"], 16) for r in records]
    pixel_hashes = [r["pixel_sha256"] for r in records]
    for i in range(len(records)):
        hi = hashes[i]
        pi = pixel_hashes[i]
        for j in range(i):
            if pi == pixel_hashes[j] or (hi ^ hashes[j]).bit_count() <= distance:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[ri] = rj

    groups = defaultdict(list)
    for i, row in enumerate(records):
        groups[find(i)].append(row)

    kept, excluded, duplicates = [], [], []
    for rows in groups.values():
        if len({r["label"] for r in rows}) > 1:
            excluded.append(rows)
        else:
            rows.sort(key=lambda r: r["path"])
            representative = dict(rows[0])
            representative["group_id"] = min(r["sha256"] for r in rows)
            representative["group_members"] = [r["path"] for r in rows]
            kept.append(representative)
            if len(rows) > 1:
                duplicates.append(rows)
    return kept, excluded, duplicates


def assign_splits(rows: list[dict], seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    result = []
    for label in LABELS:
        subset = sorted((dict(r) for r in rows if r["label"] == label), key=lambda r: r["sha256"])
        if len(subset) < 20:
            raise ValueError(f"Need >=20 independent images for {label}, found {len(subset)}")
        rng.shuffle(subset)
        n = len(subset)
        a, b = int(n * 0.70), int(n * 0.85)
        for i, row in enumerate(subset):
            row["split"] = "train" if i < a else "val" if i < b else "test"
            result.append(row)
    return result


def infer_lettuce_source(filename: str) -> str:
    if filename.startswith("plantwild_"):
        return "plantwild_lettuce"
    if filename.startswith("rf_"):
        return "roboflow_lettuce"
    return "kaggle_lettuce"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chili-dir", type=Path, default=ROOT / "data/chili_plant_disease")
    parser.add_argument("--lettuce-dir", type=Path, default=ROOT / "data/lettuce_plant_disease")
    parser.add_argument("--background-dir", type=Path, default=ROOT / "data/vision_external/prepared/backgrounds")
    parser.add_argument("--archive", type=Path, default=ROOT / "data/vision_external/plantvillage-original.zip")
    parser.add_argument("--output", type=Path, default=ROOT / "data/vision_external/prepared_multicrop_13class")
    parser.add_argument("--max-per-lettuce-class", type=int, default=180)
    parser.add_argument("--max-negatives", type=int, default=250)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    background = args.background_dir
    if not background.is_dir() or not any(background.glob("*")):
        background.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(args.archive) as archive:
            members = sorted(
                n for n in archive.namelist()
                if "/Background_without_leaves/" in n and n.lower().endswith((".jpg", ".jpeg", ".png"))
            )
            for name in members:
                (background / Path(name).name).write_bytes(archive.read(name))

    candidates: list[tuple[Path, str, str, str]] = []

    # 1. Chili 5 classes
    for path in sorted(args.chili_dir.rglob("*")):
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            raw_cls = path.parent.name
            if raw_cls not in CHILI_MAP:
                raise ValueError(f"Unexpected chili class folder: {path}")
            candidates.append((path, CHILI_MAP[raw_cls], "local_chili", raw_cls))

    # 2. Lettuce 7 classes (each disease separate)
    for path in sorted(args.lettuce_dir.rglob("*")):
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            rel = path.relative_to(args.lettuce_dir)
            top = rel.parts[0].lower()
            origin = infer_lettuce_source(path.name)
            if top == "healthy":
                candidates.append((path, "lettuce_healthy", origin, "Healthy"))
            elif top == "unhealthy":
                subtype = rel.parts[1]
                mapped = LETTUCE_UNHEALTHY_MAP.get(subtype)
                if not mapped:
                    raise ValueError(f"Unexpected lettuce unhealthy folder: {path}")
                candidates.append((path, mapped, origin, subtype))
            else:
                raise ValueError(f"Unexpected lettuce folder: {path}")

    # 3. Negative no_leaf backgrounds
    for path in sorted(background.rglob("*")):
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            candidates.append((path, "no_leaf", "plantvillage_background", "Background_without_leaves"))

    print(f"Fingerprinting {len(candidates)} candidate images...", flush=True)
    records, invalid = [], []
    for path, label, origin, subtype in candidates:
        try:
            pixel_hash, phash = fingerprint(path)
            records.append({
                "path": path.relative_to(ROOT).as_posix(),
                "label": label,
                "subtype": subtype,
                "source": origin,
                "sha256": sha256(path),
                "pixel_sha256": pixel_hash,
                "phash": f"{phash:016x}",
            })
        except (OSError, ValueError) as exc:
            invalid.append({"path": str(path), "error": str(exc)})

    print("Running SHA-256 + DCT pHash deduplication...", flush=True)
    kept, conflicts, duplicates = deduplicate(records, distance=4)

    # Cap large classes deterministically AFTER deduplication for clean class balance
    balanced = []
    for label in LABELS:
        cls_rows = sorted((r for r in kept if r["label"] == label), key=lambda r: r["sha256"])
        rng = random.Random(args.seed)
        rng.shuffle(cls_rows)
        if label == "no_leaf":
            balanced.extend(cls_rows[: args.max_negatives])
        elif label.startswith("lettuce_"):
            balanced.extend(cls_rows[: args.max_per_lettuce_class])
        else:
            balanced.extend(cls_rows)

    rows = assign_splits(balanced, seed=args.seed)
    source_breakdown = dict(Counter(r["source"] for r in rows))

    report = {
        "seed": args.seed,
        "task_name": "smartgarden_multicrop_13class",
        "class_names": LABELS,
        "raw_counts": dict(Counter(r["label"] for r in records)),
        "after_dedup_counts": dict(Counter(r["label"] for r in kept)),
        "selected_counts": dict(Counter(r["label"] for r in rows)),
        "split_counts": {
            s: dict(Counter(r["label"] for r in rows if r["split"] == s))
            for s in ("train", "val", "test")
        },
        "source_breakdown": source_breakdown,
        "invalid_count": len(invalid),
        "conflicting_group_count": len(conflicts),
        "duplicate_group_count": len(duplicates),
        "deduplication": "RGB pixel SHA-256 + 64-bit DCT perceptual hash Hamming <= 4 before splitting",
        "caps": {
            "max_per_lettuce_class": args.max_per_lettuce_class,
            "max_negatives": args.max_negatives,
        },
    }

    (args.output / "manifest.json").write_text(
        json.dumps({"class_names": LABELS, "records": rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (args.output / "audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    for label in LABELS:
        sample = [r for r in rows if r["label"] == label][:24]
        sheet = Image.new("RGB", (6 * 150, 4 * 170), "white")
        draw = ImageDraw.Draw(sheet)
        for i, row in enumerate(sample):
            with Image.open(ROOT / row["path"]) as im:
                tile = ImageOps.contain(im.convert("RGB"), (148, 145))
            x, y = (i % 6) * 150, (i // 6) * 170
            sheet.paste(tile, (x, y))
            draw.text((x, y + 146), f"{label} ({row['split']})", fill="black")
        sheet.save(args.output / f"sample_{label}.jpg")

    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
