"""Build a clean, secret-free staging directory ready to push to Hugging Face Spaces (Docker, 16 GB RAM Free).

Why stage separately?
- Sets INSTALL_VISION=true and PORT=7860 so HF Spaces runs the 6-class MobileNetV2 AI live over HTTPS.
- Excludes large historical Git blobs (>10 MB), local secrets (.env, config.h), mobile/, and hardware/.
- Includes the exact HF Spaces README.md YAML header required for Docker SDK.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / ".taste-skill" / "hf-space-staging"

HF_README = """---
title: PBL4 Smart Outdoor Garden
emoji: "\U0001F331"
colorFrom: green
colorTo: emerald
sdk: docker
app_port: 7860
short_description: Smart Outdoor Garden API, Web Dashboard, MQTT Worker & 6-Class Leaf AI
---

# PBL4 Smart Outdoor Garden — Cloud HTTPS API & Web Dashboard

Backend FastAPI + Web Dashboard + MQTT Hardware Runtime + MobileNetV2 6-class Leaf Disease AI (`healthy`, `leaf curl`, `leaf spot`, `whitefly`, `yellowish`, `no_leaf`).

Configure required secrets in **Settings -> Variables and secrets** (`DATABASE_URL`, `AUTH_TOKEN_SECRET`, `ADMIN_API_TOKEN`, `DEVICE_INGEST_TOKEN`) and variables (`ENABLE_MQTT_WORKER=true`, `MQTT_BROKER`, `MQTT_PORT`, `MQTT_TOPIC`, `MQTT_TLS`).
"""

COPY_FILES = [
    ".dockerignore",
    "api/requirements-cloud.txt",
    "api/requirements-vision.txt",
    "api/main.py",
    "api/ml_models/plant_disease_model.keras",
    "api/ml_models/plant_disease_model_metadata.json",
    "api/ml_models/plant_disease_class_names.json",
]

IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__",
    "*.pyc",
    "*.pyo",
    ".env",
    ".env.*",
    "tests",
    "node_modules",
    ".pytest_cache",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument(
        "--no-vision",
        action="store_true",
        help="Disable TensorFlow installation in the staged HF Dockerfile.",
    )
    args = parser.parse_args()

    out = args.output.resolve()
    if out.exists():
        # Preserve .git inside staging if user already initialized a HF Space remote
        for child in list(out.iterdir()):
            if child.name == ".git":
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    else:
        out.mkdir(parents=True, exist_ok=True)

    # 1. Write HF Spaces README with YAML frontmatter
    (out / "README.md").write_text(HF_README, encoding="utf-8")

    # 2. Adapt root Dockerfile for HF Spaces (PORT=7860, INSTALL_VISION=true by default)
    dockerfile_text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    if not args.no_vision:
        dockerfile_text = dockerfile_text.replace("ARG INSTALL_VISION=false", "ARG INSTALL_VISION=true", 1)
    dockerfile_text = dockerfile_text.replace("PORT=8000", "PORT=7860", 1)
    dockerfile_text = dockerfile_text.replace("${PORT:-8000}", "${PORT:-7860}", 1)
    (out / "Dockerfile").write_text(dockerfile_text, encoding="utf-8")

    # 3. Copy exact runtime files
    for rel in COPY_FILES:
        src = ROOT / rel
        if not src.is_file():
            raise FileNotFoundError(f"Required deploy file missing: {src}")
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    # 4. Copy backend app/ and static frontend/ (excluding tests & caches)
    shutil.copytree(ROOT / "api" / "app", out / "api" / "app", ignore=IGNORE_PATTERNS)
    shutil.copytree(ROOT / "frontend", out / "frontend", ignore=IGNORE_PATTERNS)

    # 5. Audit staged files: zero secrets, check max size (<10 MB HF limit without LFS)
    total_bytes = 0
    max_file = ("", 0)
    forbidden = []
    for p in out.rglob("*"):
        if ".git" in p.parts or not p.is_file():
            continue
        size = p.stat().st_size
        total_bytes += size
        if size > max_file[1]:
            max_file = (p.relative_to(out).as_posix(), size)
        if p.name == ".env" or p.name == "config.h":
            forbidden.append(str(p))

    if forbidden:
        raise RuntimeError(f"Secret file leaked into staging: {forbidden}")

    print(f"HF Space staging ready: {out}")
    print(f"Total staged size: {total_bytes / (1024 * 1024):.2f} MB")
    print(f"Largest file: {max_file[0]} ({max_file[1] / (1024 * 1024):.2f} MB)")
    if max_file[1] >= 10 * 1024 * 1024:
        print("WARNING: File >= 10 MB requires Git LFS on Hugging Face Spaces.")
    else:
        print("OK: All files are under Hugging Face's 10 MB non-LFS threshold!")


if __name__ == "__main__":
    main()
