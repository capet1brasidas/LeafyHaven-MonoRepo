import os, io, time, argparse, base64
import numpy as np
import cv2 as cv
import torch
from PIL import Image
from ultralytics import FastSAM
from diffusers import StableDiffusionInpaintPipeline

# ----------------- device/dtype -----------------
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE  = torch.float16 if torch.cuda.is_available() else torch.float32
torch.set_grad_enabled(False)
print("✅ Device:", DEVICE)

# ----------------- base64 helpers -----------------
def image_to_base64(pil_img, fmt="JPEG"):
    buf = io.BytesIO()
    pil_img.save(buf, format=fmt)
    return base64.b64encode(buf.getvalue()).decode("utf-8")

def base64_to_image(b64_string):
    b64_clean = b64_string.split(",")[-1]  # remove data:image/... header if present
    return Image.open(io.BytesIO(base64.b64decode(b64_clean))).convert("RGB")

# ----------------- utils -----------------
def pil2cv(im: Image.Image): return cv.cvtColor(np.array(im), cv.COLOR_RGB2BGR)
def cv2pil(im: np.ndarray): return Image.fromarray(cv.cvtColor(im, cv.COLOR_BGR2RGB))
def normalize_mask(m): return ((m > 127) * 255).astype(np.uint8)
def pad_square(pil_img, fill=0):
    w, h = pil_img.size; s = max(w, h)
    out = Image.new(pil_img.mode, (s, s), color=fill)
    out.paste(pil_img, ((s - w)//2, (s - h)//2))
    return out

# basic green detector for coverage check
def _veg_mask(bgr_):
    hsv = cv.cvtColor(bgr_, cv.COLOR_BGR2HSV)
    g_main  = cv.inRange(hsv, (30,20,30), (90,255,255))
    g_yell  = cv.inRange(hsv, (20,10,40), (30,255,255))
    rgb     = cv.cvtColor(bgr_, cv.COLOR_BGR2RGB).astype(np.int16)
    exg     = (2*rgb[:,:,1] - rgb[:,:,0] - rgb[:,:,2])
    g_exg   = np.where(exg > 18, 255, 0).astype(np.uint8)
    return cv.bitwise_or(cv.bitwise_or(g_main, g_yell), g_exg)

def _lawn_like(bgr_, m_):
    hsv = cv.cvtColor(bgr_, cv.COLOR_BGR2HSV)
    gray = cv.cvtColor(bgr_, cv.COLOR_BGR2GRAY)
    m = (m_>0)
    if m.ndim == 3: m = m[:,:,0] > 0
    h = hsv[:,:,0][m]
    s = hsv[:,:,1][m]
    lap_var = cv.Laplacian(gray, cv.CV_64F).var()
    edges = cv.Canny(gray, 80, 160)
    edge_density = edges[m].mean() if m.sum() else 0
    return (h.std() < 6.0 and s.mean() > 80 and lap_var < 45 and edge_density < 15)

def main():
    parser = argparse.ArgumentParser(description="Green Haven Rooftop Greening – Base64 mode")
    parser.add_argument("--image", required=True, help="Path OR base64 string of the rooftop image")
    parser.add_argument("--scheme", required=True, choices=["extensive","intensive"])
    parser.add_argument("--seed", type=int, default=8741)
    parser.add_argument("--is_b64", action="store_true", help="Interpret input as Base64 string")
    args = parser.parse_args()

    # --- load image ---
    if args.is_b64:
        print("📥 Decoding Base64 input ...")
        img = base64_to_image(args.image)
    else:
        img = Image.open(args.image).convert("RGB")

    print("📸 Input received.")

    # --- models ---
    SAM = FastSAM("/cache/models/FastSAM-x.pt")
    pipe = StableDiffusionInpaintPipeline.from_pretrained(
        "stabilityai/stable-diffusion-2-inpainting",
        torch_dtype=DTYPE, safety_checker=None
    ).to(DEVICE)

    # ------------ SAM mask ------------
    bgr = pil2cv(img)
    pred = SAM.predict(source=bgr, imgsz=1024, conf=0.4, iou=0.72, retina_masks=True, verbose=False)
    raw = []
    if hasattr(pred[0], "masks"):
        for m in pred[0].masks.data.cpu().numpy():
            raw.append(cv.resize((m*255).astype(np.uint8), (bgr.shape[1], bgr.shape[0]), cv.INTER_NEAREST))
    if not raw:
        raise RuntimeError("No mask found")

    best = max(raw, key=lambda x: (x > 0).sum())
    mask = normalize_mask(best)

    # GrabCut refine
    gc = np.where(mask > 0, cv.GC_PR_FGD, cv.GC_BGD).astype(np.uint8)
    bgd, fgd = np.zeros((1,65),np.float64), np.zeros((1,65),np.float64)
    cv.grabCut(bgr, gc, None, bgd, fgd, 2, cv.GC_INIT_WITH_MASK)
    mask = np.where((gc == cv.GC_FGD) | (gc == cv.GC_PR_FGD), 255, 0).astype(np.uint8)
    mask = cv.GaussianBlur(mask, (25,25), 0)

    # Intensive-only cleanup
    if args.scheme == "intensive":
        k_big   = cv.getStructuringElement(cv.MORPH_ELLIPSE, (17,17))
        k_small = cv.getStructuringElement(cv.MORPH_ELLIPSE, (7,7))
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, k_big,  iterations=1)
        mask = cv.morphologyEx(mask, cv.MORPH_OPEN,  k_small, iterations=1)
        dist = cv.distanceTransform((mask > 0).astype(np.uint8), cv.DIST_L2, 3)
        mask = ((dist > 6) * 255).astype(np.uint8)
        mask = cv.GaussianBlur(mask, (15,15), 0)

    # ------------ prompts ------------
    if args.scheme == "intensive":
        prompt = (
            "ultra-realistic photo of a fully vegetated intensive rooftop garden inside the masked roof area; "
            "entire roof densely covered with green shrubs, ornamental grasses, and compact multi-stem trees "
            "between 2 m and 4 m tall; rich overlapping foliage forming a thick continuous green canopy "
            "with visible height variation and natural clusters; healthy vibrant leaves; "
            "natural rooftop sunlight, realistic shadows; no visible bare roof, gravel, or empty soil patches; "
            "urban background consistent with real rooftop perspective"
        )
        neg = ("sparse vegetation, bare roof, empty soil, gravel, dry plants, turf lawn, vegetables, "
               "cgi, render, low detail, overexposed, plastic look, moss carpet, planters, boxes, "
               "concrete frames, uniform hedge, fence, people, furniture, pergola")
        steps, strength, guidance = 115, 0.998, 13.2
    else:
        prompt  = "flat rooftop fully covered in grass sedum and low vegetation, realistic lighting"
        neg     = "trees, furniture, people, sky, low quality"
        steps, strength, guidance = 40, 0.98, 7.0

    # SD2 prefers 768 x 768
    TARGET = 768
    if args.scheme == "intensive":
        img_sq  = pad_square(img, fill=(0,0,0))
        mask_sq = pad_square(Image.fromarray(mask).convert("L"), 0)
        img_in  = img_sq.resize((TARGET, TARGET), Image.BICUBIC)
        mask_in = mask_sq.resize((TARGET, TARGET), Image.NEAREST)
    else:
        img_in  = img.resize((TARGET, TARGET), Image.BICUBIC)
        mask_in = Image.fromarray(mask).resize((TARGET, TARGET), Image.NEAREST)

    # ------------ diffusion ------------
    gen = torch.Generator(device=DEVICE).manual_seed(args.seed)
    t0 = time.time()
    autocast = torch.autocast("cuda", enabled=(DEVICE == "cuda"))
    with autocast:
        out = pipe(
            prompt=prompt, negative_prompt=neg,
            image=img_in, mask_image=mask_in,
            guidance_scale=guidance, num_inference_steps=steps,
            generator=gen, strength=strength
        ).images[0]
    print(f"🌱 Generated in {time.time()-t0:.1f}s")

    # --- overlay visualisation ---
    overlay = bgr.copy()
    overlay[mask > 0] = (0.35 * overlay[mask > 0] + 0.65 * np.array([0, 220, 0])).astype(np.uint8)
    overlay_pil = cv2pil(overlay)

    # --- Base64 encode outputs ---
    out_b64 = image_to_base64(out)
    overlay_b64 = image_to_base64(overlay_pil)

    print("\n✅ Output images converted to Base64 strings.")
    print("Overlay (green mask) Base64:\n", overlay_b64[:200], "...")
    print("Generated Rooftop Base64:\n", out_b64[:200], "...")

    # --- Display images (optional, if interactive) ---
    try:
        from IPython.display import display
        print("\n🟩 Detected rooftop mask overlay:")
        display(overlay_pil)
        print("\n🌿 AI-generated greening result:")
        display(out)
    except ImportError:
        pass

if __name__ == "__main__":
    main()