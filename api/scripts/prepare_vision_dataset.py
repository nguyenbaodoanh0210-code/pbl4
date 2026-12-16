"""Audit chili images and prepare a reproducible, deduplicated six-class manifest.

Source images are never changed. Exact/near duplicates with conflicting labels
are quarantined in the report, not arbitrarily relabelled. Splits are made AFTER
deduplication. Public background images are only an experimental negative class.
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
from PIL import Image, ImageOps, ImageDraw
from scipy.fft import dctn

ROOT = Path(__file__).resolve().parents[1]
LABELS = ["healthy", "leaf curl", "leaf spot", "whitefly", "yellowish", "no_leaf"]
SOURCE_URL = "https://data.mendeley.com/datasets/tywbtsjrjv/1"
ARCHIVE_URL = "https://data.mendeley.com/public-files/datasets/tywbtsjrjv/files/d5652a28-c1d8-4b76-97f3-72fb80f94efc/file_downloaded"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(path):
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


def deduplicate(records, distance=4):
    """Connected perceptual groups cannot leak between training and evaluation."""
    parent = list(range(len(records)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, a in enumerate(records):
        for j in range(i):
            b = records[j]
            if a["pixel_sha256"] == b["pixel_sha256"] or (int(a["phash"], 16) ^ int(b["phash"], 16)).bit_count() <= distance:
                parent[find(i)] = find(j)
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


def assign_splits(rows, seed=42):
    rng = random.Random(seed)
    result = []
    for label in LABELS:
        subset = sorted((dict(r) for r in rows if r["label"] == label), key=lambda r: r["sha256"])
        if len(subset) < 20:
            raise ValueError(f"Need >=20 independent images for {label}, found {len(subset)}")
        rng.shuffle(subset)
        n = len(subset)
        a, b = int(n * .7), int(n * .85)
        for i, row in enumerate(subset):
            row["split"] = "train" if i < a else "val" if i < b else "test"
            result.append(row)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ROOT / "data/vision_external/plantvillage-original.zip")
    parser.add_argument("--negative-dir", type=Path, help="Optional real, manually labelled no-leaf images")
    parser.add_argument("--output", type=Path, default=ROOT / "data/vision_external/prepared")
    parser.add_argument("--max-negatives", type=int, default=500)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.negative_dir:
        background = args.negative_dir
        source = "User-labelled real camera backgrounds"
    else:
        background = args.output / "backgrounds"
        background.mkdir(exist_ok=True)
        with zipfile.ZipFile(args.archive) as archive:
            members = sorted(n for n in archive.namelist() if "/Background_without_leaves/" in n and n.lower().endswith((".jpg", ".jpeg", ".png")))
            if not members:
                raise ValueError("Archive has no Background_without_leaves class")
            for name in members:
                # No extractall: only validated flat image basenames are written.
                (background / Path(name).name).write_bytes(archive.read(name))
        source = SOURCE_URL
    candidates = []
    for path in sorted((ROOT / "data/chili_plant_disease").rglob("*")):
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
            if path.parent.name not in LABELS[:-1]:
                raise ValueError(f"Unexpected label: {path}")
            candidates.append((path, path.parent.name, "local_chili"))
    candidates.extend((p, "no_leaf", source) for p in sorted(background.rglob("*")) if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    records, invalid = [], []
    for path, label, origin in candidates:
        try:
            pixel_hash, phash = fingerprint(path)
            records.append({"path": path.relative_to(ROOT).as_posix(), "label": label, "source": origin,
                            "sha256": sha256(path), "pixel_sha256": pixel_hash, "phash": f"{phash:016x}"})
        except (OSError, ValueError) as exc:
            invalid.append({"path": str(path), "error": str(exc)})
    kept, conflicts, duplicates = deduplicate(records)
    negative = sorted((r for r in kept if r["label"] == "no_leaf"), key=lambda r: r["sha256"])
    random.Random(42).shuffle(negative)
    kept = [r for r in kept if r["label"] != "no_leaf"] + negative[:args.max_negatives]
    rows = assign_splits(kept)
    report = {"seed": 42, "class_names": LABELS, "raw_counts": dict(Counter(r["label"] for r in records)),
              "split_counts": {s: dict(Counter(r["label"] for r in rows if r["split"] == s)) for s in ("train", "val", "test")},
              "invalid": invalid, "conflicting_groups": conflicts, "duplicate_groups": duplicates,
              "deduplication": "RGB pixel SHA256 and DCT perceptual hash Hamming <=4, one representative per connected group",
              "source_url": source, "archive_url": ARCHIVE_URL if not args.negative_dir else None,
              "archive_sha256": sha256(args.archive) if not args.negative_dir else None,
              "limitations": ["Source plant/capture-session identities unknown; perceptual grouping is not a guarantee of independent plants.",
                              "Public background images differ from real ESP32 camera images.",
                              "Supplied MobileNetV2 pretraining data is unknown; test overlap with its pretraining cannot be excluded."]}
    (args.output / "manifest.json").write_text(json.dumps({"class_names": LABELS, "records": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.output / "audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    # Contact sheets for visual sanity checking, not a claim of full label review.
    for label in LABELS:
        sample = [r for r in rows if r["label"] == label][:24]
        sheet = Image.new("RGB", (6 * 150, 4 * 170), "white")
        draw = ImageDraw.Draw(sheet)
        for i, row in enumerate(sample):
            with Image.open(ROOT / row["path"]) as im:
                tile = ImageOps.contain(im.convert("RGB"), (148, 145))
            x, y = (i % 6) * 150, (i // 6) * 170
            sheet.paste(tile, (x, y))
            draw.text((x, y + 146), f"{label} {row['split']}", fill="black")
        sheet.save(args.output / f"sample_{label.replace(' ', '_')}.jpg")
    print(json.dumps({k: report[k] for k in ("raw_counts", "split_counts")}, indent=2), flush=True)
    print(f"Conflicting groups: {len(conflicts)}; duplicate groups: {len(duplicates)}; invalid: {len(invalid)}", flush=True)


if __name__ == "__main__":
    main()
