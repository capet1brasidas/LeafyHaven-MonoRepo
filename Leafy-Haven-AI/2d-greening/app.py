# ===============================================================
# 🌿 Green Haven Rooftop Greening — ONE-CELL Colab App
# ===============================================================

import os, io, time, random
import numpy as np, cv2 as cv, torch
from PIL import Image
from IPython.display import display
from ultralytics import FastSAM
from diffusers import StableDiffusionInpaintPipeline
from tkinter import Tk, filedialog
import base64
from fastapi.responses import JSONResponse

# optional: CLIP not required; ignore if missing
try:
    import open_clip  # no install step; fine if this fails
    _HAS_CLIP = True
except Exception:
    _HAS_CLIP = False

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE  = torch.float16 if torch.cuda.is_available() else torch.float32
torch.set_grad_enabled(False)
print("✅ Device:", DEVICE)

# ---------- helpers ----------
def pil2cv(im): return cv.cvtColor(np.array(im), cv.COLOR_RGB2BGR)
def cv2pil(im): return Image.fromarray(cv.cvtColor(im, cv.COLOR_BGR2RGB))
def normalize_mask(m): return ((m>127)*255).astype(np.uint8)

# keep aspect ratio when squaring (preserve mode for RGB/L)
def pad_square(pil_img, fill=0):
    w, h = pil_img.size
    s = max(w, h)
    out = Image.new(pil_img.mode, (s, s), color=fill)
    out.paste(pil_img, ((s - w) // 2, (s - h) // 2))
    return out

def b64_strip_header(b64: str) -> str:
    return b64.split(",", 1)[1] if "," in b64 else b64

def b64_to_pil(b64: str) -> Image.Image:
    raw = base64.b64decode(b64_strip_header(b64))
    return Image.open(io.BytesIO(raw)).convert("RGB")

def pil_to_b64(img: Image.Image, fmt: str = "PNG") -> str:
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return base64.b64encode(buf.getvalue()).decode("utf-8")

# ---------- models ----------
SAM = FastSAM("FastSAM-x.pt")
midas = torch.hub.load("intel-isl/MiDaS","MiDaS_small",trust_repo=True).to(DEVICE).eval()
midas_tx = torch.hub.load("intel-isl/MiDaS","transforms",trust_repo=True).small_transform
pipe = StableDiffusionInpaintPipeline.from_pretrained(
    "stabilityai/stable-diffusion-2-inpainting",
    torch_dtype=DTYPE, safety_checker=None).to(DEVICE)

# =========================================
# RUN THE ORIGINAL INTERACTIVE FLOW LOCALLY
# =========================================
if __name__ == "__main__":
    # ---------- upload ----------
    Tk().withdraw()  # hides the empty Tkinter window
    IMG_PATH = filedialog.askopenfilename(
        title="Select a rooftop image",
        filetypes=[("Image files", "*.jpg *.jpeg *.png *.webp")]
    )
    assert IMG_PATH, "❌ No image selected!"
    print("📸 Using:", IMG_PATH)
    img = Image.open(IMG_PATH).convert("RGB")

    # ---------- choose scheme ----------
    scheme = input("Type 'extensive' for grass or 'intensive' for shrubs/trees → ").strip().lower()
    assert scheme in ("extensive","intensive"), "Choose either 'extensive' or 'intensive'"

    # ---------- auto mask ----------
    bgr = pil2cv(img)
    pred = SAM.predict(source=bgr, imgsz=1024, conf=0.4, iou=0.72, retina_masks=True, verbose=False)
    raw = []
    for m in (pred[0].masks.data.cpu().numpy() if hasattr(pred[0],"masks") else []):
        raw.append(cv.resize((m*255).astype(np.uint8), (bgr.shape[1], bgr.shape[0]), cv.INTER_NEAREST))
    assert raw, "No mask found"
    best = max(raw, key=lambda x:(x>0).sum())
    mask = normalize_mask(best)
    
    # grabcut refine
    gc = np.where(mask>0, cv.GC_PR_FGD, cv.GC_BGD).astype(np.uint8)
    bgd, fgd = np.zeros((1,65),np.float64), np.zeros((1,65),np.float64)
    cv.grabCut(bgr, gc, None, bgd, fgd, 2, cv.GC_INIT_WITH_MASK)
    mask = np.where((gc==cv.GC_FGD)|(gc==cv.GC_PR_FGD),255,0).astype(np.uint8)
    mask = cv.GaussianBlur(mask,(25,25),0)
    
    # ---- intensive-only cleanup (keep off parapets) ----
    if scheme == "intensive":
        k_big   = cv.getStructuringElement(cv.MORPH_ELLIPSE, (17,17))
        k_small = cv.getStructuringElement(cv.MORPH_ELLIPSE, (7,7))
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, k_big,  iterations=1)
        mask = cv.morphologyEx(mask, cv.MORPH_OPEN,  k_small, iterations=1)
        dist = cv.distanceTransform((mask > 0).astype(np.uint8), cv.DIST_L2, 3)
        mask = ((dist > 6) * 255).astype(np.uint8)
        mask = cv.GaussianBlur(mask, (15,15), 0)
    
    if scheme == "intensive":
        # Full lush intensive rooftop garden (dense shrubs + 2–4 m small trees)
        prompt = (
            "ultra-realistic photo of a fully vegetated intensive rooftop garden inside the masked roof area; "
            "entire roof densely covered with green shrubs, ornamental grasses, and compact multi-stem trees "
            "between 2 m and 4 m tall; rich overlapping foliage forming a thick continuous green canopy "
            "but with visible height variation and natural clusters; "
            "healthy vibrant leaves, deep greens with subtle golden and reddish tones; "
            "natural rooftop sunlight, realistic shadows, crisp depth, "
            "no visible bare roof, no gravel, no empty soil patches; "
            "urban background consistent with real rooftop perspective"
        )
        neg = (
            "sparse vegetation, bare roof, empty soil, gravel, dry plants, turf lawn, vegetables, "
            "cgi, render, low detail, overexposed, plastic look, moss carpet, "
            "planters, boxes, concrete frames, uniform hedge, fence, people, furniture, pergola"
        )
        steps     = 115
        strength  = 0.998
        guidance  = 13.2
       
    else:
        prompt = "flat rooftop fully covered in grass sedum and low vegetation, realistic lighting"
        neg    = "trees, furniture, people, sky, low quality"
        steps = 40
        strength = 0.98
        guidance = 7.0
    
    
    # --- SD2 prefers 768x768; resize only for inpainting ---
    TARGET = 768
    if scheme == "intensive":
        img_sq  = pad_square(img, fill=(0,0,0))                      # RGB
        mask_sq = pad_square(Image.fromarray(mask).convert("L"), 0)  # single-channel
        img_in  = img_sq.resize((TARGET, TARGET), Image.BICUBIC)
        mask_in = mask_sq.resize((TARGET, TARGET), Image.NEAREST)
    else:
        img_in  = img.resize((TARGET, TARGET), Image.BICUBIC)
        mask_in = Image.fromarray(mask).resize((TARGET, TARGET), Image.NEAREST)
    
    # ---------- run diffusion ----------
    t0 = time.time()
    gen = torch.Generator(device=DEVICE).manual_seed(8741)
    with torch.autocast("cuda", enabled=(DEVICE=="cuda")):
        out = pipe(
            prompt=prompt, negative_prompt=neg,
            image=img_in, mask_image=mask_in,
            guidance_scale=guidance, num_inference_steps=steps,
            generator=gen, strength=strength
        ).images[0]
    t1 = time.time()
    print(f"🌱 Generated in {t1-t0:.1f}s")
    
    # ---------- vegetation coverage check (intensive only) ----------
    def _veg_mask(bgr_):
        hsv = cv.cvtColor(bgr_, cv.COLOR_BGR2HSV)
        g_main  = cv.inRange(hsv, (30,20,30), (90,255,255))   # green
        g_yell  = cv.inRange(hsv, (20,10,40), (30,255,255))   # yellow-green (dry grasses)
        rgb     = cv.cvtColor(bgr_, cv.COLOR_BGR2RGB).astype(np.int16)
        exg     = (2*rgb[:,:,1] - rgb[:,:,0] - rgb[:,:,2])   # Excess-Green
        g_exg   = np.where(exg > 18, 255, 0).astype(np.uint8)
        return cv.bitwise_or(cv.bitwise_or(g_main, g_yell), g_exg)
    
    def _lawn_like(bgr_, m_):
        # Detect flat uniform lawn (low color variance + low edge/texture)
        hsv = cv.cvtColor(bgr_, cv.COLOR_BGR2HSV)
        gray = cv.cvtColor(bgr_, cv.COLOR_BGR2GRAY)
        m = (m_>0)
        if m.ndim == 3: m = m[:,:,0] > 0
        h = hsv[:,:,0][m]
        s = hsv[:,:,1][m]
        lap_var = cv.Laplacian(gray, cv.CV_64F).var()
        edges = cv.Canny(gray, 80, 160)
        edge_density = edges[m].mean() if m.sum() else 0
        # thresholds tuned to reject uniform turf plates
        return (h.std() < 6.0 and s.mean() > 80 and lap_var < 45 and edge_density < 15)
    
    if scheme == "intensive":
        out_bgr = pil2cv(out)
        green   = _veg_mask(out_bgr)
        m = np.array(mask_in.resize((green.shape[1], green.shape[0]), Image.NEAREST))
        if m.ndim == 3: m = m[:,:,0]
        m = (m > 0).astype(np.uint8)
    
        covered = ((green > 0) & (m > 0)).sum()
        total   = (m > 0).sum()
        ratio   = covered / max(total, 1)
    
        # retry for density if needed
        if ratio < 0.45:
            gen2    = torch.Generator(device=DEVICE).manual_seed(int(time.time()) % 2_000_000_000)
            prompt2 = (
                prompt + ", increase density and tree height, ensure full canopy coverage with rich shadows "
                "and no exposed roof or soil visible anywhere"
            )
    
            with torch.autocast("cuda", enabled=(DEVICE=="cuda")):
                out = pipe(
                    prompt=prompt2, negative_prompt=neg,
                    image=img_in, mask_image=mask_in,
                    guidance_scale=12.0, num_inference_steps=80,
                    generator=gen2, strength=0.998
                ).images[0]
            out_bgr = pil2cv(out)
    
        # NEW: if result still looks like a flat lawn, force a shrubs+trees retry once
        m_for_check = np.array(mask_in.resize(out_bgr.shape[1::-1], Image.NEAREST))
        if m_for_check.ndim == 3: m_for_check = m_for_check[:,:,0]
        if _lawn_like(out_bgr, m_for_check):
            gen3 = torch.Generator(device=DEVICE).manual_seed((int(time.time())+7) % 2_000_000_000)
            prompt3 = (
                prompt + ", boost biodiversity and foliage layering, keep 2–4 m trees distinct yet dense, "
                "fill remaining gaps with mid-height shrubs and grasses"
            )
            with torch.autocast("cuda", enabled=(DEVICE=="cuda")):
                out = pipe(
                    prompt=prompt3, negative_prompt=neg,
                    image=img_in, mask_image=mask_in,
                    guidance_scale=12.0, num_inference_steps=78,
                    generator=gen3, strength=0.996
                ).images[0]
    
    # ---------- overlay ----------
    overlay = bgr.copy()
    overlay[mask>0]=(0.35*overlay[mask>0]+0.65*np.array([0,220,0])).astype(np.uint8)
    overlay_pil=cv2pil(overlay)
    
    # ---------- show ----------
    print("\nDetected rooftop:")
    display(overlay_pil)
    print("After image:")
    display(out)
    
    # --- base64 outputs (no behavior change; just variables you can use) ---
    result_b64  = pil_to_b64(out, fmt="PNG")                 # final generated image
    mask_b64    = pil_to_b64(Image.fromarray(mask), "PNG")   # auto mask
    overlay_b64 = pil_to_b64(overlay_pil, fmt="JPEG")        # green overlay preview
    
# =========================
# FastAPI — add-on (no model changes)
# =========================
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Create a single pipeline/SAM instance to reuse for speed
# (uses the same objects you instantiate above if present)
_API_SAM = None
_API_PIPE = None

def _get_api_sam():
    # Reuse the global SAM if it exists; otherwise create it
    global _API_SAM
    if _API_SAM is None:
        _API_SAM = globals().get("SAM") or FastSAM("FastSAM-x.pt")
    return _API_SAM


USE_XFORMERS = os.getenv("USE_XFORMERS", "0") == "1"

def _get_api_pipe():
    global _API_PIPE
    if _API_PIPE is None:
        _API_PIPE = StableDiffusionInpaintPipeline.from_pretrained(
            "stabilityai/stable-diffusion-2-inpainting",
            torch_dtype=DTYPE, safety_checker=None
        ).to(DEVICE)
        if USE_XFORMERS:
            try:
                _API_PIPE.enable_xformers_memory_efficient_attention()
                print("⚡ xFormers attention ENABLED")
            except Exception as e:
                print(f"⚠️ Could not enable xFormers: {e}")
        else:
            print("🎯 Standard attention (parity mode)")
    return _API_PIPE

# Simple auto-mask using the same logic you already use above
def _auto_mask_from_bgr(bgr: np.ndarray, scheme: str = "extensive") -> Image.Image:
    sam = _get_api_sam()
    pred = sam.predict(source=bgr, imgsz=1024, conf=0.4, iou=0.72,
                       retina_masks=True, verbose=False)
    raw = []
    h, w = bgr.shape[:2]
    if hasattr(pred[0], "masks") and pred[0].masks is not None:
        for m in pred[0].masks.data.cpu().numpy():
            m = (m * 255).astype(np.uint8)
            if m.shape != (h, w):
                m = cv.resize(m, (w, h), cv.INTER_NEAREST)
            raw.append(m)
    if not raw:
        raise RuntimeError("No mask found")
    best = max(raw, key=lambda x: (x > 0).sum())
    mask = normalize_mask(best)

    # GrabCut refine (same as local)
    gc = np.where(mask > 0, cv.GC_PR_FGD, cv.GC_BGD).astype(np.uint8)
    bgd, fgd = np.zeros((1,65), np.float64), np.zeros((1,65), np.float64)
    cv.grabCut(bgr, gc, None, bgd, fgd, 2, cv.GC_INIT_WITH_MASK)
    mask = np.where((gc == cv.GC_FGD) | (gc == cv.GC_PR_FGD), 255, 0).astype(np.uint8)
    mask = cv.GaussianBlur(mask, (25,25), 0)

    # 🔒 Intensive-only cleanup (identical to your local script)
    if scheme == "intensive":
        k_big   = cv.getStructuringElement(cv.MORPH_ELLIPSE, (17,17))
        k_small = cv.getStructuringElement(cv.MORPH_ELLIPSE, (7,7))
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, k_big,  iterations=1)
        mask = cv.morphologyEx(mask, cv.MORPH_OPEN,  k_small, iterations=1)
        dist = cv.distanceTransform((mask > 0).astype(np.uint8), cv.DIST_L2, 3)
        mask = ((dist > 6) * 255).astype(np.uint8)
        mask = cv.GaussianBlur(mask, (15,15), 0)

    return Image.fromarray(mask).convert("L")

# Build prompts exactly like your current script
def _build_prompts_for_scheme(scheme: str) -> tuple[str, str, int, float, float]:
    if scheme == "intensive":
        prompt = (
            "ultra-realistic photo of a fully vegetated intensive rooftop garden inside the masked roof area; "
            "entire roof densely covered with green shrubs, ornamental grasses, and compact multi-stem trees "
            "between 2 m and 4 m tall; rich overlapping foliage forming a thick continuous green canopy "
            "but with visible height variation and natural clusters; "
            "healthy vibrant leaves, deep greens with subtle golden and reddish tones; "
            "natural rooftop sunlight, realistic shadows, crisp depth, "
            "no visible bare roof, no gravel, no empty soil patches; "
            "urban background consistent with real rooftop perspective"
        )
        negative = (
            "sparse vegetation, bare roof, empty soil, gravel, dry plants, turf lawn, vegetables, "
            "cgi, render, low detail, overexposed, plastic look, moss carpet, "
            "planters, boxes, concrete frames, uniform hedge, fence, people, furniture, pergola"
        )
        steps = 115
        strength = 0.998
        guidance = 13.2
    else:
        prompt = "flat rooftop fully covered in grass sedum and low vegetation, realistic lighting"
        negative = "trees, furniture, people, sky, low quality"
        steps = 40
        strength = 0.98
        guidance = 7.0
    return prompt, negative, steps, strength, guidance
    
# ---------- vegetation coverage helpers (for intensive retry) ----------
def _veg_mask(bgr_: np.ndarray) -> np.ndarray:
    hsv = cv.cvtColor(bgr_, cv.COLOR_BGR2HSV)
    g_main  = cv.inRange(hsv, (30,20,30), (90,255,255))   # green
    g_yell  = cv.inRange(hsv, (20,10,40), (30,255,255))   # yellow-green
    rgb     = cv.cvtColor(bgr_, cv.COLOR_BGR2RGB).astype(np.int16)
    exg     = (2*rgb[:,:,1] - rgb[:,:,0] - rgb[:,:,2])   # Excess-Green
    g_exg   = np.where(exg > 18, 255, 0).astype(np.uint8)
    return cv.bitwise_or(cv.bitwise_or(g_main, g_yell), g_exg)

def _lawn_like(bgr_: np.ndarray, m_: np.ndarray) -> bool:
    hsv  = cv.cvtColor(bgr_, cv.COLOR_BGR2HSV)
    gray = cv.cvtColor(bgr_, cv.COLOR_BGR2GRAY)
    m = (m_>0)
    if m.ndim == 3: m = m[:,:,0] > 0
    h = hsv[:,:,0][m]
    s = hsv[:,:,1][m]
    lap_var = cv.Laplacian(gray, cv.CV_64F).var()
    edges = cv.Canny(gray, 80, 160)
    edge_density = edges[m].mean() if m.sum() else 0
    return (h.std() < 6.0 and s.mean() > 80 and lap_var < 45 and edge_density < 15)

# FastAPI app + CORS
app = FastAPI(title="Green Haven Rooftop Greening API", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class InferenceRequest(BaseModel):
    image_b64: str
    mask_b64: str | None = None
    scheme: str = "extensive"   # "extensive" or "intensive"

class InferenceResponse(BaseModel):
    image_b64: str
    meta: dict

@app.options("/{path:path}")
async def preflight_handler(path: str):
    return Response(status_code=204)

@app.get("/health")
def health():
    return {"device": DEVICE, "dtype": str(DTYPE)}

@app.get("/plants")
def plants():
    # Your script doesn’t use CSV plant lists — return empty for compatibility.
    return JSONResponse([])

@app.post("/infer", response_model=InferenceResponse)
def infer(req: InferenceRequest):
    # Decode image
    try:
        image = b64_to_pil(req.image_b64)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Bad image_b64: {e}")

    scheme = (req.scheme or "extensive").strip().lower()
    if scheme not in ("extensive", "intensive"):
        raise HTTPException(status_code=400, detail="scheme must be 'extensive' or 'intensive'")

    # Get/compute mask
    if req.mask_b64:
        try:
            mask_image = b64_to_pil(req.mask_b64).convert("L")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Bad mask_b64: {e}")
    else:
        bgr = cv.cvtColor(np.array(image), cv.COLOR_RGB2BGR)
        mask_image = _auto_mask_from_bgr(bgr, scheme=scheme)  # 👈 pass scheme


    # Build prompts identical to your script
    prompt, negative, steps, strength, guidance = _build_prompts_for_scheme(scheme)

    # Resize exactly like your script
    TARGET = 768
    if scheme == "intensive":
        img_sq  = pad_square(image, fill=(0,0,0))
        mask_sq = pad_square(mask_image.convert("L"), 0)
        img_in  = img_sq.resize((TARGET, TARGET), Image.BICUBIC)
        mask_in = mask_sq.resize((TARGET, TARGET), Image.NEAREST)
    else:
        img_in  = image.resize((TARGET, TARGET), Image.BICUBIC)
        mask_in = mask_image.resize((TARGET, TARGET), Image.NEAREST)

    # Run pipeline with the SAME params you use, including retries for 'intensive'
    pipe = _get_api_pipe()
    gen = torch.Generator(device=DEVICE).manual_seed(8741)
    with torch.autocast("cuda", enabled=(DEVICE == "cuda")):
        out = pipe(
            prompt=prompt, negative_prompt=negative,
            image=img_in, mask_image=mask_in,
            guidance_scale=guidance, num_inference_steps=steps,
            generator=gen, strength=strength
        ).images[0]

    if scheme == "intensive":
        # ----- density check (ratio of green inside mask) -----
        out_bgr = cv.cvtColor(np.array(out), cv.COLOR_RGB2BGR)
        green   = _veg_mask(out_bgr)

        m = np.array(mask_in.resize((green.shape[1], green.shape[0]), Image.NEAREST))
        if m.ndim == 3: m = m[:,:,0]
        m = (m > 0).astype(np.uint8)

        covered = ((green > 0) & (m > 0)).sum()
        total   = (m > 0).sum()
        ratio   = covered / max(total, 1)

        if ratio < 0.45:
            gen2    = torch.Generator(device=DEVICE).manual_seed(int(time.time()) % 2_000_000_000)
            prompt2 = (
                prompt + ", increase density and tree height, ensure full canopy coverage with rich shadows "
                "and no exposed roof or soil visible anywhere"
            )
            with torch.autocast("cuda", enabled=(DEVICE == "cuda")):
                out = pipe(
                    prompt=prompt2, negative_prompt=negative,
                    image=img_in, mask_image=mask_in,
                    guidance_scale=12.0, num_inference_steps=80,
                    generator=gen2, strength=0.998
                ).images[0]
            out_bgr = cv.cvtColor(np.array(out), cv.COLOR_RGB2BGR)

        # ----- flat-lawn check, force shrubs+trees once -----
        m_for_check = np.array(mask_in.resize(out_bgr.shape[1::-1], Image.NEAREST))
        if m_for_check.ndim == 3: m_for_check = m_for_check[:,:,0]
        if _lawn_like(out_bgr, m_for_check):
            gen3 = torch.Generator(device=DEVICE).manual_seed((int(time.time())+7) % 2_000_000_000)
            prompt3 = (
                prompt + ", boost biodiversity and foliage layering, keep 2–4 m trees distinct yet dense, "
                "fill remaining gaps with mid-height shrubs and grasses"
            )
            with torch.autocast("cuda", enabled=(DEVICE == "cuda")):
                out = pipe(
                    prompt=prompt3, negative_prompt=negative,
                    image=img_in, mask_image=mask_in,
                    guidance_scale=12.0, num_inference_steps=78,
                    generator=gen3, strength=0.996
                ).images[0]


    return InferenceResponse(
        image_b64=pil_to_b64(out, fmt="PNG"),
        meta={
            "scheme": scheme,
            "width": image.size[0],
            "height": image.size[1],
            "device": DEVICE,
            "guidance": guidance,
            "steps": steps,
            "seed": 8741,
            "strength": strength,
        }
    )
