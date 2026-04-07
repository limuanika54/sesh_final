# Eco Vision: Bangladesh 🌿

Satellite NDVI · Ecosystem Services · 64 Districts · 2010–2035

## Deploy free on Streamlit Community Cloud

### Step 1 — Push to GitHub
```bash
git init && git add .
git commit -m "Eco Vision Bangladesh"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/eco-vision-bd.git
git push -u origin main
```

### Step 2 — Deploy
1. Go to https://share.streamlit.io  →  sign in with GitHub
2. New app → select repo → branch `main` → file `app.py`
3. Deploy — live in ~1 minute

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Using real raster data
Replace `simulate_ndvi_from_bytes` with:
```python
import rasterio, io, numpy as np
def simulate_ndvi_from_bytes(raw, dist_type, year):
    with rasterio.open(io.BytesIO(raw)) as src:
        data = src.read(1).astype(float)
        data[data == src.nodata] = np.nan
        return round(float(np.nanmean(data)), 4)
```
Then add `rasterio` to requirements.txt.
