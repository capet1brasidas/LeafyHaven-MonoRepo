# ===== BASE IMAGE =====
FROM pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime

# Non-interactive & basic env
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Centralised caches
ENV TORCH_HOME=/cache/torch
ENV HF_HOME=/cache/hf
ENV HUGGINGFACE_HUB_CACHE=/cache/hf
ENV XDG_CACHE_HOME=/cache

# ===== SYSTEM SETUP =====
RUN apt-get update \
 && apt-get install -y --no-install-recommends git wget unzip ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# ===== PYTHON LIBRARIES =====
# NOTE: torch/torchvision already match CUDA 12.4 in the base; do NOT reinstall.
RUN pip install --no-cache-dir -U pip && \
    pip install --no-cache-dir \
      numpy==2.2.1 \
      scipy==1.14.1 \
      opencv-python-headless==4.12.0.88 \
      diffusers==0.31.0 \
      transformers==4.45.2 \
      tokenizers==0.20.1 \
      accelerate==0.34.2 \
      huggingface-hub==0.25.2 \
      safetensors>=0.4.5 \
      ultralytics==8.2.79 \
      pillow \
      matplotlib==3.9.2 \
      pandas \
      hf_transfer \
      fastapi \
      "uvicorn[standard]" && \
    pip cache purge

# Optional: open_clip (library only; checkpoints prefetched below)
RUN python - <<'PY'
import sys, subprocess
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "open_clip_torch"])
except Exception as e:
    print("open_clip optional install skipped:", e)
PY

# ===== FOLDERS =====
WORKDIR /app
RUN mkdir -p /cache/hf /cache/torch /cache/models /data/in /data/out

# ===== PREFETCH MODELS (ONLINE DURING BUILD) =====

# 1) FastSAM weights (your code uses "FastSAM-x.pt")
RUN wget -O /cache/models/FastSAM-x.pt \
  https://github.com/ultralytics/assets/releases/download/v8.3.0/FastSAM-x.pt

# 2) Stable Diffusion 2 Inpainting (heavy weights into HF cache)
RUN python - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download(
    repo_id="stabilityai/stable-diffusion-2-inpainting",
    cache_dir="/cache/hf",
    resume_download=True
)
PY

# 3) MiDaS: small model + transforms cached via torch.hub into TORCH_HOME
RUN python - <<'PY'
import torch
torch.hub.load('intel-isl/MiDaS', 'MiDaS_small', trust_repo=True)
torch.hub.load('intel-isl/MiDaS', 'transforms', trust_repo=True)
PY

# 4) open_clip: prefetch two popular checkpoints to run fully offline later
#    - ViT-B/32 (laion2b_s34b_b79k)
#    - ViT-L/14 (openai)
RUN python - <<'PY'
import os
os.makedirs("/cache/models/open_clip", exist_ok=True)
import open_clip, torch

# Cache directory will be under XDG_CACHE_HOME (/cache)
# This call downloads both model weights and tokenizer vocab if needed.
open_clip.create_model_and_transforms(
    model_name="ViT-B-32", pretrained="laion2b_s34b_b79k"
)
open_clip.create_model_and_transforms(
    model_name="ViT-L-14", pretrained="openai"
)
print("open_clip checkpoints prefetched.")
PY

# ===== COPY PROJECT CODE =====
COPY . /app

# ===== RUNTIME: FORCE OFFLINE AFTER PREFETCH =====
ENV TRANSFORMERS_OFFLINE=1
ENV DIFFUSERS_OFFLINE=1
ENV HF_HUB_OFFLINE=1
ENV INPUT_DIR=/data/in
ENV OUTPUT_DIR=/data/out
ENV ASSETS_DIR=/app/assets

# Expose API port if you're serving FastAPI
EXPOSE 7860

# ===== ENTRYPOINT =====
# Make sure your app module exposes `app = FastAPI()` if using API;
# otherwise, change to run your CLI script directly.
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860", "--log-level", "info"]
