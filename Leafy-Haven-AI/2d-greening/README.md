
# 🌿 Green-Haven-AI — Rooftop Greening Service

### Setup and Usage Instructions

To run the **Green-Haven-AI rooftop greening service**, follow these steps:

---

## 1️⃣ Prerequisites

Ensure **Python 3.12** is installed.

```bash
python3 --version
```

> ✅ Python 3.12 is required for compatibility with the pinned library versions.

---

## 2️⃣ Create and Activate a Virtual Environment

```bash
python3 -m venv venv
```

Activate it:

**On macOS/Linux:**

```bash
source venv/bin/activate
```

**On Windows:**

```bash
venv\Scripts\activate
```

---

## 3️⃣ Install Dependencies

Install all required packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```


## 4️⃣ Run the Local Interactive App

To run the one-cell interactive greening app locally:

```bash
python app.py
```

* A file picker will appear to let you select a rooftop image.
* Type `"extensive"` for grass/sedum or `"intensive"` for shrubs and trees.
* The script will:

  * Detect the rooftop area automatically
  * Generate a photorealistic greening preview
  * Display before/after results and print timing information

---

## 5️⃣ Run as a Web API Service

Start the **FastAPI** server:

```bash
uvicorn green_haven_onecell:app --host 0.0.0.0 --port 7860
```

Check service health:

```bash
curl http://localhost:7860/health
```

Send an inference request:

```bash
curl -X POST http://localhost:7860/infer \
  -H "Content-Type: application/json" \
  -d '{"image_b64":"<your-base64-image>","scheme":"intensive"}'
```

Response includes the final greening image (base64) and metadata such as steps, seed, guidance, and generation device.

---

## 6️⃣ Optional — Run as a System Service (Linux)

To auto-start the Green-Haven service on boot:

```bash
sudo systemctl daemon-reload
sudo systemctl enable greenhaven
sudo systemctl start greenhaven
```

This assumes you have a `greenhaven.service` file under `/etc/systemd/system/` pointing to your FastAPI launch command (uvicorn).

---

## ✅ Output

* The CLI version displays before/after images directly in the console notebook (Colab/Jupyter-compatible).
* The API version returns base64-encoded images and metadata.
* Processing time on GPU is typically 1–2 minutes for 768×768 images.



