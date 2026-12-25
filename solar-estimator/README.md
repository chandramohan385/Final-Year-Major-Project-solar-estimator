# High-Resolution Solar Rooftop Energy Potential Estimator
### Measure a roof from satellite images and see what solar could earn on it

An end-to-end full-stack geospatial platform that outlines rooftops on satellite imagery using classical computer vision (OpenCV GrabCut), calculates physical usable surface areas, and computes annual solar generation potential ($kWh$), payback periods, financial ROI, and carbon offset metrics.

---

## 🏗️ Architecture & Tech Stack

```
solar-estimator/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI Entrypoint & CORS setup
│   │   ├── api/                 # Endpoints (/predict, /estimate, /segment-image, /reports)
│   │   ├── core/                # Config, Supabase client & SQLite persistent cache
│   │   ├── services/            # Esri imagery download & Geospatial Math Engine
│   │   └── ml/                  # OpenCV GrabCut roof segmentation (+ unused, untrained U-Net)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/          # Map, globe, result sheet, dialogs, print report
│   │   ├── utils/               # API calls, calculations, panel layout, formatting (+ tests)
│   │   ├── App.jsx              # Application state
│   │   ├── main.jsx             # React entrypoint
│   │   └── index.css            # All styles; colours are set at the top
│   ├── package.json
│   └── vite.config.js
```

### Backend
- **Framework**: Python 3.11, [FastAPI](https://fastapi.tiangolo.com/), Uvicorn
- **Computer Vision**: OpenCV GrabCut, seeded at the map target, with contrast and greenness checks that reject water, trees and blank tiles (`backend/app/ml/segmentation.py`). Uploaded photos use an Otsu brightness threshold. `unet_model.py` defines a small PyTorch U-Net for future work; it is not trained and does not affect any result.
- **Geospatial Math**: [Shapely](https://shapely.readthedocs.io/) geometry manipulation, Web Mercator pixel resolution projection, NASA/NREL solar irradiance modeling.
- **Data Persistence**: [Supabase](https://supabase.com/) client with built-in persistent SQLite cache fallback for instant offline/local execution.

### Frontend
- **Framework**: React 18, [Vite](https://vitejs.dev/)
- **Styling**: Plain CSS, with the Shrikhand and Hind typefaces bundled in the app
- **Map**: Leaflet with **Esri World Imagery** satellite tiles; Three.js for the globe and the 3D roof

---

## 📐 Mathematical Formulation

### 1. Ground Sample Distance (GSD) & Usable Area
At latitude $\phi$ and zoom level $z$ (default $z=18$):
$$\text{Resolution (m/px)} = \frac{156543.03392 \times \cos\left(\frac{\phi \cdot \pi}{180}\right)}{2^z}$$

$$\text{Gross Area } (m^2) = \text{Total Building Pixels} \times \left(\text{Resolution}\right)^2$$

$$\text{Usable Area } (m^2) = \text{Gross Area} \times f(\text{Gross Area})$$

The usable fraction $f$ keeps houses (up to 250 m²) at household scale, then rises smoothly to 70% for roofs of 1000 m² and above. See `usable_area_for()` in `geo_engine.py`.

### 2. Photovoltaic Energy Yield
$$\text{Annual Energy } (kWh) = \text{Usable Area } (m^2) \times \text{Solar Irradiance } (kWh/m^2/yr) \times \eta_{panel} \times PR$$
- $\eta_{panel}$: Module efficiency (default $20\%$)
- $PR$: Performance ratio / system derate (default $0.75$)

### 3. Decarbonization & Economic Amortization
$$\text{Carbon Offset (Metric Tons/yr)} = \frac{\text{Annual Energy } (kWh) \times 0.675 \text{ kg CO}_2/kWh}{1000}$$

(India: CEA CO₂ Baseline Database v22.0, FY 2025-26, one factor for the whole Indian Grid.)

$$\text{Estimated CapEx} = \text{Usable Area} \times \text{Cost per } m^2$$

$$\text{Simple Payback (Years)} = \frac{\text{CapEx}}{\text{Annual Electricity Bill Savings}}$$

$$\text{25-Year ROI } (\%) = \frac{(\text{Savings} \times 25) - \text{CapEx}}{\text{CapEx}} \times 100$$

---

## 🚀 Quickstart Guide

### 1. Launch Backend (FastAPI)
```bash
cd solar-estimator/backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API Docs available at: `http://localhost:8000/docs`

### 2. Launch Frontend (Vite React)
```bash
cd solar-estimator/frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your web browser.

### 3. Run the Tests
```bash
cd solar-estimator/backend
pip install -r requirements-dev.txt
python -m pytest

cd ../frontend
npm test
```

---

## 🕹️ Using the App

1. **Find a roof**: search for an address or enter `latitude, longitude`, then move the map until the target is on the roof. The globe is there for jumping further away.
2. **Scan or draw**: "Scan roof" outlines the roof with OpenCV GrabCut. "Draw roof" lets you click its corners yourself.
3. **Correct the outline**: drag any corner and the figures update as you move it. The 1 m × 2 m panels on the map are drawn to scale.
4. **See it in the sun**: switch to "In the sun" for a 3D model of the measured roof, then drag the sun to see the shadows and output through an average day.
5. **Change the assumptions**: electricity price, installation cost, panel efficiency and system losses.
6. **Use a photo**: measure the bright areas of a drone or satellite photo, using the ground size of one pixel.
7. **Past scans and printing**: reopen earlier scans, or print a one-page estimate with a scale drawing of the roof.
