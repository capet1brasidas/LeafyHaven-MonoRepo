# ===== BASE IMAGE =====
FROM pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime

# Prevent interactive prompts
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    TORCH_HOME=/cache/torch \
    HF_HOME=/cache/hf \
    HUGGINGFACE_HUB_CACHE=/cache/hf \
    XDG_CACHE_HOME=/cache \
    HF_HUB_ENABLE_HF_TRANSFER=1

# ===== SYSTEM SETUP =====
RUN apt-get update \
 && apt-get install -y --no-install-recommends git wget unzip ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# ===== PYTHON LIBRARIES =====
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
      ultralytics>=8.2.78 \
      timm==0.9.12 \
      pillow \
      matplotlib==3.9.2 \
      pandas \
      hf_transfer \
      fastapi \
      "uvicorn[standard]" && \
    pip cache purge

# ===== FOLDERS =====
WORKDIR /app
RUN mkdir -p /cache/hf /cache/torch /cache/models /data/in

# ===== PREFETCH MODELS =====
# FastSAM-x weights (matches code expecting FastSAM-x.pt)
RUN wget -O /cache/models/FastSAM-x.pt \
  https://github.com/CASIA-IVA-Lab/FastSAM/releases/download/v1.0/FastSAM-x.pt

# Stable Diffusion 2 Inpainting (HF cache)
RUN python - <<'PY'
from huggingface_hub import snapshot_download
snapshot_download("stabilityai/stable-diffusion-2-inpainting",
                  cache_dir="/cache/hf", resume_download=True)
PY

# MiDaS (torch.hub) + transforms (uses TORCH_HOME)
RUN python - <<'PY'
import torch
torch.hub.load('intel-isl/MiDaS','MiDaS_small', trust_repo=True)
torch.hub.load('intel-isl/MiDaS','transforms',  trust_repo=True)
PY

# ===== COPY PROJECT CODE =====
COPY . /app

# ===== RUNTIME ENV (set offline AFTER prefetch) =====
ENV TRANSFORMERS_OFFLINE=1 \
    DIFFUSERS_OFFLINE=1 \
    HF_HUB_OFFLINE=1 \
    INPUT_DIR=/data/in \
    OUTPUT_DIR=/data/in \
    ASSETS_DIR=/app/assets

# Publish API port (only needed if using FastAPI)
EXPOSE 7860

# ===== DEFAULT ENTRYPOINT =====
# If you HAVE a FastAPI app with `app = FastAPI()` in app.py:
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860", "--log-level", "info"]

# If you DON'T have an API and just run a script, use this instead:
# CMD ["python", "app.py"]
