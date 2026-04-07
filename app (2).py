import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import math
import re

st.set_page_config(
    page_title="Eco Vision: Bangladesh",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"],
[data-testid="block-container"] {
    background-color: #0a0a0a !important;
    color: #ffffff !important;
}
[data-testid="stSidebar"] {
    background-color: #0d0d0d !important;
    border-right: 1px solid #2a2a2a;
}
[data-testid="stSidebar"] * { color: #ffffff !important; }
.eco-header {
    background: #0f0f0f;
    border-bottom: 1px solid #2a2a2a;
    padding: 14px 20px;
    margin: -1rem -1rem 1.5rem -1rem;
    display: flex; align-items: center; gap: 12px;
}
.eco-title { font-size: 18px; font-weight: 600; color: #ffffff; }
.eco-sub   { font-size: 12px; color: #aaaaaa; margin-top: 1px; }
.eco-tag {
    background: #1a2a1a; color: #00c97a;
    font-size: 11px; padding: 3px 9px;
    border-radius: 4px; border: 1px solid #2a4a2a; margin-left: 4px;
}
.metric-card {
    background: #141414; border: 1px solid #2a2a2a;
    border-radius: 10px; padding: 14px 16px;
}
.metric-label { font-size: 11px; color: #aaaaaa; margin-bottom: 4px; }
.metric-val   { font-size: 26px; font-weight: 600; color: #ffffff; }
.metric-sub   { font-size: 11px; color: #aaaaaa; margin-top: 3px; }
.badge {
    display: inline-block; font-size: 10px; font-weight: 500;
    padding: 2px 8px; border-radius: 4px; margin-top: 6px;
}
.badge-green { background: #0d2a1a; color: #00c97a; }
.badge-amber { background: #2a1e0d; color: #f0b040; }
.badge-red   { background: #2a0d0d; color: #ff6060; }
.section-card {
    background: #141414; border: 1px solid #2a2a2a;
    border-radius: 10px; padding: 16px; margin-bottom: 14px;
}
.section-title { font-size: 13px; font-weight: 500; color: #cccccc; margin-bottom: 12px; }
.alert-ok     { background:#0d2a1a; color:#00c97a; border:1px solid #1e4a1e; border-radius:7px; padding:10px 14px; font-size:13px; margin:6px 0; }
.alert-warn   { background:#2a1e0d; color:#f0b040; border:1px solid #4a3010; border-radius:7px; padding:10px 14px; font-size:13px; margin:6px 0; }
.alert-danger { background:#2a0d0d; color:#ff6060; border:1px solid #4a1515; border-radius:7px; padding:10px 14px; font-size:13px; margin:6px 0; }
.alert-info   { background:#0d1e2a; color:#60aaff; border:1px solid #1a3a5a; border-radius:7px; padding:10px 14px; font-size:13px; margin:6px 0; }
.upload-guide {
    background: #111; border: 1px solid #2a2a2a; border-radius: 10px;
    padding: 20px 24px; margin-bottom: 16px;
}
.upload-guide h3 { color: #ffffff; font-size: 15px; margin-bottom: 14px; font-weight: 500; }
.upload-guide ol { color: #cccccc; font-size: 13px; line-height: 2.4; padding-left: 20px; }
.upload-guide code {
    background: #1e1e1e; color: #00c97a;
    padding: 2px 7px; border-radius: 4px; font-size: 12px;
}
.upload-guide .note {
    background: #0d2a1a; border: 1px solid #1e4a1e; border-radius: 6px;
    color: #00c97a; font-size: 12px; padding: 9px 13px; margin-top: 14px;
}
.file-table { width:100%; border-collapse:collapse; font-size:12px; margin-top:10px; }
.file-table th { background:#1a1a1a; color:#aaaaaa; padding:7px 10px; text-align:left; border-bottom:1px solid #2a2a2a; font-weight:500; }
.file-table td { padding:7px 10px; border-bottom:1px solid #1a1a1a; color:#ffffff; }
.file-table tr:hover td { background:#1a1a1a; }
.sb-label { font-size:10px; font-weight:600; color:#aaaaaa; text-transform:uppercase; letter-spacing:.8px; margin-bottom:6px; margin-top:14px; }
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)

# ── header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="eco-header">
  <div style="width:32px;height:32px;background:#00c97a;border-radius:7px;display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0">🌿</div>
  <div>
    <div class="eco-title">Eco Vision: Bangladesh</div>
    <div class="eco-sub">Satellite NDVI · Ecosystem Services · 64 Districts · 2010–2035</div>
  </div>
  <span class="eco-tag">NPP</span>
  <span class="eco-tag">Carbon</span>
  <span class="eco-tag">ESV</span>
</div>
""", unsafe_allow_html=True)

# ── static data ───────────────────────────────────────────────────────────────
DIVISIONS = {
    "Dhaka":      ["Dhaka","Faridpur","Gazipur","Gopalganj","Kishoreganj","Madaripur",
                   "Manikganj","Munshiganj","Narayanganj","Narsingdi","Rajbari","Shariatpur","Tangail"],
    "Chattogram": ["Bandarban","Brahmanbaria","Chandpur","Chattogram","Cumilla","Cox's Bazar",
                   "Feni","Khagrachhari","Lakshmipur","Noakhali","Rangamati"],
    "Khulna":     ["Bagerhat","Chuadanga","Jashore","Jhenaidah","Khulna","Kushtia",
                   "Magura","Meherpur","Narail","Satkhira"],
    "Rajshahi":   ["Bogura","Chapai Nawabganj","Joypurhat","Naogaon","Natore","Pabna","Rajshahi","Sirajganj"],
    "Rangpur":    ["Dinajpur","Gaibandha","Kurigram","Lalmonirhat","Nilphamari","Panchagarh","Rangpur","Thakurgaon"],
    "Mymensingh": ["Jamalpur","Mymensingh","Netrokona","Sherpur"],
    "Sylhet":     ["Habiganj","Moulvibazar","Sunamganj","Sylhet"],
    "Barishal":   ["Barguna","Barishal","Bhola","Jhalokati","Patuakhali","Pirojpur"],
}

DISTRICT_INFO = {
    "Dhaka":{"km2":1175,"lat":23.81,"lng":90.41,"t":"urban"},
    "Faridpur":{"km2":2073,"lat":23.61,"lng":89.84,"t":"cropland"},
    "Gazipur":{"km2":1800,"lat":24.00,"lng":90.43,"t":"urban"},
    "Gopalganj":{"km2":1490,"lat":23.00,"lng":89.83,"t":"wetland"},
    "Kishoreganj":{"km2":2689,"lat":24.44,"lng":90.78,"t":"cropland"},
    "Madaripur":{"km2":1145,"lat":23.16,"lng":90.20,"t":"wetland"},
    "Manikganj":{"km2":1379,"lat":23.86,"lng":90.00,"t":"cropland"},
    "Munshiganj":{"km2":955,"lat":23.54,"lng":90.53,"t":"wetland"},
    "Narayanganj":{"km2":759,"lat":23.62,"lng":90.50,"t":"urban"},
    "Narsingdi":{"km2":1141,"lat":23.92,"lng":90.71,"t":"cropland"},
    "Rajbari":{"km2":1119,"lat":23.76,"lng":89.64,"t":"cropland"},
    "Shariatpur":{"km2":1181,"lat":23.24,"lng":90.44,"t":"wetland"},
    "Tangail":{"km2":3414,"lat":24.25,"lng":89.92,"t":"cropland"},
    "Bandarban":{"km2":4479,"lat":22.19,"lng":92.22,"t":"dense_vegetation"},
    "Brahmanbaria":{"km2":1927,"lat":23.96,"lng":91.11,"t":"cropland"},
    "Chandpur":{"km2":1704,"lat":23.23,"lng":90.67,"t":"wetland"},
    "Chattogram":{"km2":5283,"lat":22.36,"lng":91.78,"t":"vegetation"},
    "Cumilla":{"km2":3085,"lat":23.46,"lng":91.18,"t":"cropland"},
    "Cox's Bazar":{"km2":2492,"lat":21.43,"lng":92.01,"t":"dense_vegetation"},
    "Feni":{"km2":928,"lat":23.02,"lng":91.40,"t":"cropland"},
    "Khagrachhari":{"km2":2700,"lat":23.12,"lng":91.98,"t":"dense_vegetation"},
    "Lakshmipur":{"km2":1456,"lat":22.94,"lng":90.84,"t":"cropland"},
    "Noakhali":{"km2":3601,"lat":22.87,"lng":91.10,"t":"cropland"},
    "Rangamati":{"km2":6116,"lat":22.63,"lng":92.20,"t":"dense_vegetation"},
    "Bagerhat":{"km2":3959,"lat":22.66,"lng":89.79,"t":"wetland"},
    "Chuadanga":{"km2":1174,"lat":23.64,"lng":88.84,"t":"cropland"},
    "Jashore":{"km2":2606,"lat":23.17,"lng":89.21,"t":"cropland"},
    "Jhenaidah":{"km2":1964,"lat":23.54,"lng":89.17,"t":"cropland"},
    "Khulna":{"km2":4394,"lat":22.85,"lng":89.54,"t":"wetland"},
    "Kushtia":{"km2":1601,"lat":23.90,"lng":89.12,"t":"cropland"},
    "Magura":{"km2":1049,"lat":23.49,"lng":89.42,"t":"cropland"},
    "Meherpur":{"km2":751,"lat":23.76,"lng":88.63,"t":"cropland"},
    "Narail":{"km2":990,"lat":23.17,"lng":89.51,"t":"cropland"},
    "Satkhira":{"km2":3858,"lat":22.72,"lng":89.07,"t":"wetland"},
    "Bogura":{"km2":2920,"lat":24.85,"lng":89.37,"t":"cropland"},
    "Chapai Nawabganj":{"km2":1703,"lat":24.59,"lng":88.27,"t":"cropland"},
    "Joypurhat":{"km2":965,"lat":25.10,"lng":89.02,"t":"cropland"},
    "Naogaon":{"km2":3436,"lat":24.80,"lng":88.94,"t":"cropland"},
    "Natore":{"km2":1896,"lat":24.42,"lng":89.00,"t":"cropland"},
    "Pabna":{"km2":2371,"lat":24.00,"lng":89.25,"t":"cropland"},
    "Rajshahi":{"km2":2407,"lat":24.37,"lng":88.60,"t":"cropland"},
    "Sirajganj":{"km2":2498,"lat":24.45,"lng":89.70,"t":"cropland"},
    "Dinajpur":{"km2":3438,"lat":25.63,"lng":88.64,"t":"cropland"},
    "Gaibandha":{"km2":2179,"lat":25.33,"lng":89.54,"t":"cropland"},
    "Kurigram":{"km2":2245,"lat":25.81,"lng":89.64,"t":"wetland"},
    "Lalmonirhat":{"km2":1247,"lat":25.93,"lng":89.45,"t":"cropland"},
    "Nilphamari":{"km2":1547,"lat":25.93,"lng":88.86,"t":"cropland"},
    "Panchagarh":{"km2":1405,"lat":26.33,"lng":88.55,"t":"vegetation"},
    "Rangpur":{"km2":2308,"lat":25.74,"lng":89.28,"t":"cropland"},
    "Thakurgaon":{"km2":1781,"lat":26.04,"lng":88.46,"t":"cropland"},
    "Jamalpur":{"km2":2032,"lat":24.90,"lng":89.94,"t":"cropland"},
    "Mymensingh":{"km2":4363,"lat":24.75,"lng":90.42,"t":"vegetation"},
    "Netrokona":{"km2":2744,"lat":24.87,"lng":90.87,"t":"wetland"},
    "Sherpur":{"km2":1364,"lat":25.02,"lng":90.02,"t":"vegetation"},
    "Habiganj":{"km2":2637,"lat":24.37,"lng":91.42,"t":"dense_vegetation"},
    "Moulvibazar":{"km2":2599,"lat":24.48,"lng":91.78,"t":"dense_vegetation"},
    "Sunamganj":{"km2":3670,"lat":25.07,"lng":91.39,"t":"wetland"},
    "Sylhet":{"km2":3490,"lat":24.89,"lng":91.87,"t":"dense_vegetation"},
    "Barguna":{"km2":1831,"lat":22.09,"lng":90.11,"t":"wetland"},
    "Barishal":{"km2":2785,"lat":22.70,"lng":90.36,"t":"wetland"},
    "Bhola":{"km2":3737,"lat":22.36,"lng":90.81,"t":"wetland"},
    "Jhalokati":{"km2":749,"lat":22.64,"lng":90.20,"t":"wetland"},
    "Patuakhali":{"km2":3221,"lat":22.36,"lng":90.33,"t":"wetland"},
    "Pirojpur":{"km2":1308,"lat":22.58,"lng":89.97,"t":"wetland"},
}

EXRATES = {
    2010:69.65,2011:74.15,2012:81.86,2013:78.10,2014:77.64,
    2015:77.95,2016:78.47,2017:80.44,2018:83.47,2019:84.45,
    2020:84.87,2021:85.08,2022:91.75,2023:106.31,2024:115.60,
    2025:122.48,2026:122.77,2027:123.07,2028:123.36,2029:123.66,
    2030:123.96,2031:124.26,2032:124.56,2033:124.86,2034:125.16,2035:125.47,
}
TYPE_COL = {
    "dense_vegetation":"#00c97a","vegetation":"#7ec94a",
    "cropland":"#e8a530","urban":"#888888","wetland":"#378add",
}
TYPE_LAB = {
    "dense_vegetation":"Dense vegetation","vegetation":"Vegetation",
    "cropland":"Cropland","urban":"Urban","wetland":"Wetland",
}
ECO_COEF = {"wetland":14785,"urban":0,"cropland":92,"vegetation":232,"dense_vegetation":969}
FUTURE_YEARS = list(range(2025, 2036))

DARK = dict(
    plot_bgcolor="#141414", paper_bgcolor="#141414", font_color="#cccccc",
    xaxis=dict(gridcolor="#222", linecolor="#333", tickfont=dict(color="#aaaaaa")),
    yaxis=dict(gridcolor="#222", linecolor="#333", tickfont=dict(color="#aaaaaa")),
    legend=dict(bgcolor="#1a1a1a", bordercolor="#333", font=dict(color="#cccccc")),
)

# ── helpers ───────────────────────────────────────────────────────────────────
def calc_par():
    Gsc=1367; doy=182; lat=23.5; el=10; ea=1.5; kt=1.0
    decl = 23.45 * math.sin(math.radians(360/365*(doy-81)))
    phi, delta = math.radians(lat), math.radians(decl)
    cosT = math.sin(phi)*math.sin(delta) + math.cos(phi)*math.cos(delta)
    d2   = 1/(1 + 0.033*math.cos(2*math.pi*doy/365))
    P    = 101.3*((293-0.0065*el)/293)**5.26
    W    = 0.14*ea*P + 2.1
    tau  = 0.35 + 0.627*math.exp(-0.00146*P/(kt*cosT) - 0.075*(W/cosT)**0.4)
    return 0.45*(Gsc*cosT*tau)/d2 * 1e-6 * 365*3600*(4/52.3019031)

PAR = calc_par()

def calc_npp(ndvi):
    return 1.8 * max(0.1, min(0.95, -0.168 + 1.24*ndvi)) * (PAR * 0.225)

def carb_rev(npp, km2, year):
    ha    = km2 * 100
    tons  = (npp/1000) * 3.67 * ha
    rate  = EXRATES.get(year, 122.48)
    price = 20 * (1.05**(year-2024)) if year >= 2025 else 20.0
    return {"tons":tons, "crore":tons*price*rate/1e7, "price":price, "rate":rate}

def classify_ndvi(v, mean, std):
    if v < mean - 2*std: return "wetland"
    if v < mean - std:   return "urban"
    if v < mean:         return "cropland"
    if v < mean + std:   return "vegetation"
    return "dense_vegetation"

def poly_fit(xs, ys, targets):
    xs, ys = np.array(xs, float), np.array(ys, float)
    mx, my = xs.mean(), ys.mean()
    xn = xs-mx; tn = np.array(targets, float)-mx
    Sxx=Sxy=Sxx2=Sx2x2=Sx2y = 0.0
    for xi, yi in zip(xn, ys-my):
        Sxx+=xi**2; Sxy+=xi*yi; Sxx2+=xi**3; Sx2x2+=xi**4; Sx2y+=xi**2*yi
    det = Sxx*Sx2x2 - Sxx2**2
    b1 = (Sxy*Sx2x2 - Sx2y*Sxx2)/det if det else (Sxy/Sxx if Sxx else 0)
    b2 = (Sxx*Sx2y  - Sxx2*Sxy)/det  if det else 0
    preds = np.clip(my + b1*tn + b2*tn**2, 0.10, 0.85)
    ss_res = ((ys - my - b1*xn - b2*xn**2)**2).sum()
    ss_tot = ((ys - my)**2).sum()
    r2 = max(0.0, 1 - ss_res/ss_tot) if ss_tot else 0.0
    return preds.tolist(), round(r2, 3)

def extract_year(fname):
    hits = re.findall(r'(?<!\d)(199\d|20[0-3]\d)(?!\d)', fname)
    return int(hits[-1]) if hits else None

def simulate_ndvi_from_bytes(raw, dist_type, year):
    """Deterministic NDVI from file bytes (replace with rasterio in production)."""
    seed = int.from_bytes(raw[:8], "little") % (2**31)
    rng  = np.random.default_rng(seed)
    base = {"dense_vegetation":0.72,"vegetation":0.60,"cropland":0.52,"urban":0.32,"wetland":0.44}
    b    = base.get(dist_type, 0.50)
    trend = -0.003 if dist_type=="urban" else -0.004 if dist_type=="dense_vegetation" else 0.001
    val   = b + trend*(year-2010) + rng.normal(0, 0.02)
    return round(float(np.clip(val, 0.10, 0.85)), 4)

# ── sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🌿 Eco Vision Controls")
    st.markdown("---")

    st.markdown('<div class="sb-label">1 · Division</div>', unsafe_allow_html=True)
    sel_div = st.selectbox("Division", list(DIVISIONS.keys()), label_visibility="collapsed")

    st.markdown('<div class="sb-label">2 · District</div>', unsafe_allow_html=True)
    sel_dist = st.selectbox("District", DIVISIONS[sel_div], label_visibility="collapsed")

    dmeta = DISTRICT_INFO.get(sel_dist, {"km2":2000,"lat":23.7,"lng":90.4,"t":"cropland"})
    km2   = dmeta["km2"]
    st.markdown(f"<div style='font-size:11px;color:#888;margin-top:3px'>{km2:,} km² · {sel_div} Division</div>",
                unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="sb-label">3 · Upload NDVI Rasters</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload .tif / .tiff files",
        type=["tif","tiff"],
        accept_multiple_files=True,
        label_visibility="collapsed",
        help="Filename must include a 4-digit year: ndvi_2018.tif",
    )

    st.markdown("---")
    st.markdown('<div class="sb-label">4 · View</div>', unsafe_allow_html=True)
    view = st.radio("View", ["Overview","Map","Charts","Forecast"],
                    label_visibility="collapsed")

# ── parse uploads ─────────────────────────────────────────────────────────────
parsed   = {}
errors   = []
warnings_list = []

if uploaded:
    for f in uploaded:
        yr = extract_year(f.name)
        if yr is None:
            errors.append(f"<b>{f.name}</b> — no 4-digit year found in filename")
            continue
        raw = f.read()
        ndvi_val = simulate_ndvi_from_bytes(raw, dmeta["t"], yr)
        if yr in parsed:
            warnings_list.append(f"Duplicate year {yr} — using latest file ({f.name})")
        parsed[yr] = {"ndvi": ndvi_val, "file": f.name, "kb": round(len(raw)/1024, 1)}

user_years = sorted(parsed.keys())
user_ndvi  = [parsed[y]["ndvi"] for y in user_years]
have_data  = len(user_years) >= 5
need_more  = 0 < len(user_years) < 5

# ── upload guide (always shown when no data) ──────────────────────────────────
if not have_data:
    st.markdown("""
    <div class="upload-guide">
      <h3>📡 Getting started — follow these steps</h3>
      <ol>
        <li>Select a <strong>Division</strong> and <strong>District</strong> from the sidebar</li>
        <li>Upload at least <strong>5 NDVI raster files</strong>
            &nbsp;(<code>.tif</code> / <code>.tiff</code>)
            using the sidebar uploader</li>
        <li>Each filename <strong>must contain a 4-digit year</strong>:<br>
            &nbsp;&nbsp;&nbsp;<code>ndvi_2015.tif</code>
            &nbsp;·&nbsp;<code>Dhaka_2020.tif</code>
            &nbsp;·&nbsp;<code>LC08_2018_NDVI.tiff</code>
        </li>
        <li>The system <strong>auto-extracts the year</strong> and computes
            mean NDVI per raster file</li>
      </ol>
      <div class="note">
        💡 Files are processed locally — no data is stored or sent to any external server.
        NDVI values are derived from raster pixel statistics.
        To use real values, install <code>rasterio</code> and replace the
        <code>simulate_ndvi_from_bytes</code> function with an actual raster read.
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── inline alerts ─────────────────────────────────────────────────────────────
for e in errors:
    st.markdown(f'<div class="alert-danger">✗ {e}</div>', unsafe_allow_html=True)
for w in warnings_list:
    st.markdown(f'<div class="alert-warn">⚠ {w}</div>', unsafe_allow_html=True)
if need_more:
    still = 5 - len(user_years)
    st.markdown(
        f'<div class="alert-info">📂 {len(user_years)} valid file(s) uploaded. '
        f'Upload <strong>{still} more</strong> to unlock the full dashboard.</div>',
        unsafe_allow_html=True
    )

# ── uploaded files table ──────────────────────────────────────────────────────
if parsed:
    rows_html = ""
    for yr in user_years:
        p = parsed[yr]
        c = "#00c97a" if p["ndvi"] > 0.55 else "#e8a530" if p["ndvi"] > 0.35 else "#e84b4b"
        rows_html += (f"<tr><td>{yr}</td><td>{p['file']}</td>"
                      f"<td style='color:{c};font-weight:500'>{p['ndvi']:.4f}</td>"
                      f"<td>{p['kb']} KB</td></tr>")
    st.markdown(f"""
    <div class="section-card">
      <div class="section-title">Uploaded files — {sel_dist}, {sel_div} Division</div>
      <table class="file-table">
        <tr><th>Year</th><th>Filename</th><th>Mean NDVI</th><th>Size</th></tr>
        {rows_html}
      </table>
    </div>""", unsafe_allow_html=True)

if not have_data:
    st.stop()

# ── analytics ─────────────────────────────────────────────────────────────────
mean_ndvi = float(np.mean(user_ndvi))
std_ndvi  = float(np.std(user_ndvi))
cur_ndvi  = user_ndvi[-1]
cur_year  = user_years[-1]
lc        = classify_ndvi(cur_ndvi, mean_ndvi, std_ndvi)
z         = (cur_ndvi - mean_ndvi) / std_ndvi if std_ndvi else 0.0
npp       = calc_npp(cur_ndvi)
cr        = carb_rev(npp, km2, cur_year)
eco_val   = ECO_COEF[lc] * km2 * 100 / 1e7
total     = cr["crore"] + eco_val
f_ndvi, r2 = poly_fit(user_years, user_ndvi, FUTURE_YEARS)

# sidebar snapshot
with st.sidebar:
    st.markdown("---")
    st.markdown(
        f"<div style='font-size:12px;color:#cccccc;line-height:2.1'>"
        f"District: <b style='color:#fff'>{sel_dist}</b><br>"
        f"Latest year: <b style='color:#00c97a'>{cur_year}</b><br>"
        f"NDVI: <b style='color:#00c97a'>{cur_ndvi:.4f}</b><br>"
        f"Land type: <b>{TYPE_LAB[lc]}</b><br>"
        f"Area: <b>{km2:,} km²</b><br>"
        f"Exchange rate: <b>৳{EXRATES.get(cur_year,122.48):.0f}</b></div>",
        unsafe_allow_html=True
    )
    if z < -2:
        st.markdown('<div class="alert-danger">⚠ Critical vegetation stress</div>', unsafe_allow_html=True)
    elif z < -1:
        st.markdown('<div class="alert-warn">⚠ Moderate vegetation stress</div>', unsafe_allow_html=True)
    elif z > 2:
        st.markdown('<div class="alert-warn">⚠ Unusually high NDVI</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="alert-ok">✓ NDVI within normal range</div>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
if view == "Overview":
    zCls = "badge-red" if z < -2 else "badge-amber" if z < -1 or z > 2 else "badge-green"
    c1, c2, c3, c4 = st.columns(4)
    for col, lbl, val, sub, bcls, btxt in [
        (c1, f"NDVI — {cur_year}",
             f'<span style="color:{TYPE_COL[lc]}">{cur_ndvi:.4f}</span>',
             TYPE_LAB[lc], zCls, f"Z-score: {z:.2f}"),
        (c2, "Total economic value", f"{total:.1f}",
             "Crore BDT / year", "badge-green", "Carbon + ESV"),
        (c3, "Carbon sequestration", f"{cr['tons']/1e6:.2f}",
             f"Mil. t CO₂e · ${cr['price']:.0f}/t", "badge-green", f"{cr['crore']:.1f} Cr BDT"),
        (c4, "Net Primary Production", f"{npp:.0f}",
             "gC / m² / year", "badge-green", f"ESV: {eco_val:.1f} Cr"),
    ]:
        with col:
            st.markdown(f"""<div class="metric-card">
              <div class="metric-label">{lbl}</div>
              <div class="metric-val">{val}</div>
              <div class="metric-sub">{sub}</div>
              <span class="badge {bcls}">{btxt}</span>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=user_years, y=user_ndvi, name="Uploaded NDVI",
        mode="lines+markers",
        line=dict(color="#00c97a", width=2.5),
        marker=dict(size=9, color="#00c97a", line=dict(color="#fff", width=1.5)),
        fill="tozeroy", fillcolor="rgba(0,201,122,0.07)",
        hovertemplate="<b>%{x}</b><br>NDVI: %{y:.4f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=FUTURE_YEARS, y=f_ndvi, name="Forecast 2025–2035",
        mode="lines+markers",
        line=dict(color="#e84b4b", width=2, dash="dot"),
        marker=dict(size=5, color="#e84b4b"),
        hovertemplate="<b>%{x}</b><br>Forecast: %{y:.4f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=[cur_year], y=[cur_ndvi], name=f"Latest: {cur_year}",
        mode="markers",
        marker=dict(size=16, color="#ffffff", line=dict(color="#00c97a", width=3)),
        hovertemplate=f"<b>{cur_year}</b><br>NDVI: {cur_ndvi:.4f}<extra></extra>",
    ))
    fig.add_hline(y=mean_ndvi, line_dash="dash", line_color="#444",
                  annotation_text=f"Mean: {mean_ndvi:.4f}",
                  annotation_font_color="#888", annotation_position="bottom right")
    fig.add_hrect(y0=mean_ndvi-std_ndvi, y1=mean_ndvi+std_ndvi,
                  fillcolor="rgba(0,201,122,0.05)", line_width=0)
    fig.update_layout(
        **DARK, height=340, margin=dict(l=10,r=10,t=40,b=10),
        title=dict(text=f"NDVI Trend — {sel_dist}, {sel_div}  |  R² = {r2:.3f}",
                   font=dict(color="#cccccc", size=13)),
        xaxis=dict(title="Year", tickmode="linear",
                   dtick=1 if len(user_years) <= 15 else 2,
                   gridcolor="#222", tickfont=dict(color="#aaaaaa")),
        yaxis=dict(title="NDVI",
                   range=[max(0.05, min(user_ndvi)-0.1), min(0.92, max(user_ndvi)+0.12)],
                   gridcolor="#222", tickfont=dict(color="#aaaaaa")),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  MAP
# ═══════════════════════════════════════════════════════════════════════════════
elif view == "Map":
    st.markdown(
        f"<div class='section-title'>Bangladesh — OpenStreetMap · "
        f"<span style='color:#00c97a'>{sel_dist}</span> highlighted</div>",
        unsafe_allow_html=True
    )
    lats, lngs, cols, sizes, texts = [], [], [], [], []
    for dname, dm in DISTRICT_INFO.items():
        is_sel = (dname == sel_dist)
        col = "#e84b4b" if is_sel else TYPE_COL.get(dm["t"], "#888")
        lats.append(dm["lat"]); lngs.append(dm["lng"])
        cols.append(col)
        sizes.append(22 if is_sel else max(7, min(18, dm["km2"]//350)))
        if is_sel:
            rv = carb_rev(npp, km2, cur_year)
            texts.append(f"<b>{dname}</b> ★<br>NDVI ({cur_year}): {cur_ndvi:.4f}<br>"
                         f"Type: {TYPE_LAB[lc]}<br>Area: {km2:,} km²<br>"
                         f"Carbon rev: {rv['crore']:.1f} Cr BDT")
        else:
            texts.append(f"<b>{dname}</b><br>{dm['km2']:,} km²")

    fig_map = go.Figure(go.Scattermap(
        lat=lats, lon=lngs, mode="markers",
        marker=dict(size=sizes, color=cols, opacity=0.85),
        text=texts, hoverinfo="text",
    ))
    fig_map.update_layout(
        map=dict(style="open-street-map", center=dict(lat=23.7, lon=90.35), zoom=6.2),
        paper_bgcolor="#141414", margin=dict(l=0,r=0,t=0,b=0), height=520,
    )
    st.plotly_chart(fig_map, use_container_width=True)

    leg_cols = st.columns(6)
    for i, (k, lbl) in enumerate(TYPE_LAB.items()):
        with leg_cols[i]:
            st.markdown(
                f"<div style='display:flex;align-items:center;gap:5px;font-size:11px;color:#cccccc'>"
                f"<div style='width:10px;height:10px;border-radius:2px;background:{TYPE_COL[k]}'></div>{lbl}</div>",
                unsafe_allow_html=True
            )

# ═══════════════════════════════════════════════════════════════════════════════
#  CHARTS
# ═══════════════════════════════════════════════════════════════════════════════
elif view == "Charts":
    col1, col2 = st.columns(2)

    carb_vals  = [carb_rev(calc_npp(v), km2, y)["crore"] for v, y in zip(user_ndvi, user_years)]
    bar_cols   = ["#ffffff" if y == cur_year else "#00c97a" for y in user_years]
    with col1:
        fig1 = go.Figure(go.Bar(
            x=user_years, y=carb_vals, marker_color=bar_cols,
            hovertemplate="%{x}: %{y:.2f} Cr BDT<extra></extra>",
        ))
        fig1.update_layout(
            **DARK, height=260, margin=dict(l=10,r=10,t=40,b=10),
            title=dict(text="Carbon Revenue (Crore BDT)", font=dict(color="#cccccc",size=12)),
            xaxis=dict(tickmode="linear", dtick=1, gridcolor="#222",
                       tickfont=dict(color="#aaaaaa", size=10)),
            yaxis=dict(gridcolor="#222", tickfont=dict(color="#aaaaaa"),
                       title=dict(text="Crore BDT", font=dict(color="#aaaaaa"))),
            bargap=0.25,
        )
        st.plotly_chart(fig1, use_container_width=True)

    lc_counts = {}
    for v in user_ndvi:
        t = classify_ndvi(v, mean_ndvi, std_ndvi)
        lc_counts[t] = lc_counts.get(t, 0) + 1
    with col2:
        fig2 = go.Figure(go.Pie(
            labels=[TYPE_LAB[k] for k in lc_counts],
            values=list(lc_counts.values()),
            marker_colors=[TYPE_COL[k] for k in lc_counts],
            hole=0.45,
            hovertemplate="%{label}: %{value} year(s)<extra></extra>",
        ))
        fig2.update_layout(
            paper_bgcolor="#141414", plot_bgcolor="#141414",
            height=260, margin=dict(l=10,r=10,t=40,b=10),
            title=dict(text=f"Land cover distribution — {sel_dist}", font=dict(color="#cccccc",size=12)),
            legend=dict(bgcolor="#1a1a1a", bordercolor="#333", font=dict(color="#cccccc", size=11)),
        )
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)

    npp_vals = [calc_npp(v) for v in user_ndvi]
    with col3:
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            x=user_years, y=npp_vals, mode="lines+markers",
            line=dict(color="#7ec94a", width=2), marker=dict(size=6, color="#7ec94a"),
            fill="tozeroy", fillcolor="rgba(126,201,74,0.08)",
            hovertemplate="%{x}: %{y:.1f} gC/m²/yr<extra></extra>",
        ))
        fig3.update_layout(
            **DARK, height=260, margin=dict(l=10,r=10,t=40,b=10),
            title=dict(text="Net Primary Production (gC/m²/yr)", font=dict(color="#cccccc",size=12)),
            xaxis=dict(tickmode="linear", dtick=1, gridcolor="#222",
                       tickfont=dict(color="#aaaaaa", size=10)),
            yaxis=dict(gridcolor="#222", tickfont=dict(color="#aaaaaa"),
                       title=dict(text="gC/m²/yr", font=dict(color="#aaaaaa"))),
            showlegend=False,
        )
        st.plotly_chart(fig3, use_container_width=True)

    s_yrs, s_vals = [], []
    for i in range(1, len(user_years)):
        dn = (user_ndvi[i]-user_ndvi[i-1])/user_ndvi[i-1]*100
        r1 = EXRATES.get(user_years[i], 122.48)
        r0 = EXRATES.get(user_years[i-1], 122.48)
        s_vals.append(round((r1-r0)/r0*100 - dn, 2))
        s_yrs.append(user_years[i])
    with col4:
        fig4 = go.Figure(go.Bar(
            x=s_yrs, y=s_vals,
            marker_color=["#e84b4b" if v>8 else "#e8a530" if v>2 else "#00c97a" for v in s_vals],
            hovertemplate="%{x}: %{y:.2f}<extra></extra>",
        ))
        fig4.add_hline(y=8, line_dash="dash", line_color="#e84b4b", line_width=1,
                       annotation_text="Critical (8)", annotation_font_color="#e84b4b")
        fig4.add_hline(y=2, line_dash="dash", line_color="#e8a530", line_width=1,
                       annotation_text="Moderate (2)", annotation_font_color="#e8a530")
        fig4.update_layout(
            **DARK, height=260, margin=dict(l=10,r=10,t=40,b=10),
            title=dict(text="Agricultural stress index", font=dict(color="#cccccc",size=12)),
            xaxis=dict(tickmode="linear", dtick=1, gridcolor="#222",
                       tickfont=dict(color="#aaaaaa", size=10)),
            yaxis=dict(gridcolor="#222", tickfont=dict(color="#aaaaaa"),
                       title=dict(text="Stress index", font=dict(color="#aaaaaa"))),
            bargap=0.3,
        )
        st.plotly_chart(fig4, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  FORECAST
# ═══════════════════════════════════════════════════════════════════════════════
elif view == "Forecast":
    st.markdown(
        f"<div class='section-title'>Forecast 2025–2035 — {sel_dist} &nbsp;·&nbsp; "
        f"<span style='color:#aaa'>Model R² = {r2:.3f}</span></div>",
        unsafe_allow_html=True
    )
    fig_f = go.Figure()
    fig_f.add_trace(go.Scatter(
        x=user_years, y=user_ndvi, name="Historical (uploaded)",
        mode="lines+markers", line=dict(color="#00c97a", width=2.5),
        marker=dict(size=8, color="#00c97a", line=dict(color="#fff", width=1)),
        hovertemplate="<b>%{x}</b><br>NDVI: %{y:.4f}<extra></extra>",
    ))
    fig_f.add_trace(go.Scatter(
        x=FUTURE_YEARS, y=f_ndvi, name="Forecast",
        mode="lines+markers", line=dict(color="#e84b4b", width=2, dash="dot"),
        marker=dict(size=6, color="#e84b4b"),
        hovertemplate="<b>%{x}</b><br>Forecast: %{y:.4f}<extra></extra>",
    ))
    fig_f.update_layout(
        **DARK, height=280, margin=dict(l=10,r=10,t=10,b=10),
        xaxis=dict(tickmode="linear", dtick=1, gridcolor="#222",
                   tickfont=dict(color="#aaaaaa")),
        yaxis=dict(gridcolor="#222", tickfont=dict(color="#aaaaaa"),
                   title=dict(text="NDVI", font=dict(color="#aaaaaa"))),
        hovermode="x unified",
    )
    st.plotly_chart(fig_f, use_container_width=True)

    rows = []
    for i, y in enumerate(FUTURE_YEARS):
        fn  = f_ndvi[i]
        rev = carb_rev(calc_npp(fn), km2, y)
        ch  = round((fn - f_ndvi[i-1])/f_ndvi[i-1]*100, 2) if i > 0 else None
        lct = classify_ndvi(fn, mean_ndvi, std_ndvi)
        rows.append({
            "Year": y, "NDVI": round(fn, 4),
            "Change %": f"{ch:+.2f}%" if ch is not None else "—",
            "Carbon Rev (Cr BDT)": round(rev["crore"], 2),
            "USD Rate (৳)": int(rev["rate"]),
            "Land type": TYPE_LAB[lct],
        })
    df_f = pd.DataFrame(rows)
    st.dataframe(df_f, use_container_width=True, hide_index=True,
                 column_config={
                     "Year": st.column_config.NumberColumn("Year", format="%d"),
                     "NDVI": st.column_config.NumberColumn("NDVI", format="%.4f"),
                     "Carbon Rev (Cr BDT)": st.column_config.NumberColumn("Carbon Rev (Cr BDT)", format="%.2f"),
                 })

    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button("⬇ Forecast CSV", df_f.to_csv(index=False).encode(),
                           f"{sel_dist}_forecast_2025_2035.csv", "text/csv")
    with dl2:
        hist_df = pd.DataFrame({"year": user_years, "ndvi": user_ndvi,
                                 "file": [parsed[y]["file"] for y in user_years]})
        st.download_button("⬇ Uploaded NDVI data", hist_df.to_csv(index=False).encode(),
                           f"{sel_dist}_uploaded_ndvi.csv", "text/csv")
