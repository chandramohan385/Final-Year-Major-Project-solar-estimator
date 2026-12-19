import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
import TopBar from './components/TopBar.jsx';
import SearchForm from './components/SearchForm.jsx';
import Start from './components/Start.jsx';
import MapView from './components/MapView.jsx';
import ResultSheet from './components/ResultSheet.jsx';
import HistoryDialog from './components/HistoryDialog.jsx';
import UploadDialog from './components/UploadDialog.jsx';
import Method from './components/Method.jsx';
import PrintReport from './components/PrintReport.jsx';
import { estimateSolar, fetchSavedReports, segmentUploadedImage } from './utils/api.js';
import { calculateGeodesicArea } from './utils/geo.js';
import { computeMetrics } from './utils/solar.js';
import { HOME, distance, findPlace } from './utils/places.js';
import { coords } from './utils/format.js';

const Globe = lazy(() => import('./components/Globe.jsx'));
const RoofDay = lazy(() => import('./components/RoofDay.jsx'));

const DEFAULT_SETTINGS = {
  state: 'Telangana',
  electricityRate: 7.5,
  costPerKwp: 55000,
  panelEfficiency: 0.2,
  performanceRatio: 0.75
};

const ringOf = (metrics) => metrics?.rooftop_polygon_geojson?.features?.[0]?.geometry?.coordinates?.[0] || null;
const recompute = (m, totalArea, settings) => ({
  ...m,
  ...computeMetrics({ totalArea, lat: m.latitude, lng: m.longitude, ghi: m.solar_irradiance_kwh_m2, settings })
});

export default function App() {
  const [started, setStarted] = useState(false); // false while the opening page is shown
  const [in3d, setIn3d] = useState(false); // the measured roof as a model instead of on the map
  const [view, setView] = useState({ ...HOME, zoom: 19 }); // where the map is now
  const [goTo, setGoTo] = useState(null); // where the map has been told to go
  const [place, setPlace] = useState(HOME); // last named place
  const [globe, setGlobe] = useState(false);
  const [drawing, setDrawing] = useState(false);
  const [scanning, setScanning] = useState(false);
  const [drawnRing, setDrawnRing] = useState(null); // shown while it is being measured
  const [metrics, setMetrics] = useState(null);
  const [error, setError] = useState(null);
  const [finding, setFinding] = useState(false);
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [dialog, setDialog] = useState(null); // 'history' | 'upload'
  const [scans, setScans] = useState(undefined);
  const latestSettings = useRef(settings);
  latestSettings.current = settings;
  const latestScan = useRef(0);

  useEffect(() => {
    if (dialog === 'history') fetchSavedReports().then(setScans);
  }, [dialog]);

  const nameOf = (at) => (place.name && distance(place, at) < 60 ? place.name : coords(at.lat, at.lng));

  // Drops the current result, and any scan still on its way
  const clearResult = () => {
    setIn3d(false);
    latestScan.current += 1;
    setScanning(false);
    setDrawnRing(null);
    setMetrics(null);
    setError(null);
  };

  // `reopened` is for a scan already in the history: it is not saved again, and if the server
  // will not accept its outline the roof is scanned afresh
  const scan = async ({ lat, lng, name, ring = null, reopened = false }) => {
    const id = (latestScan.current += 1);
    const used = settings;
    setIn3d(false);
    setScanning(true);
    setError(null);
    setDrawing(false);
    setDrawnRing(ring);
    const { data, error: problem } = await estimateSolar({
      latitude: lat, longitude: lng, zoom: view.zoom, address: name, settings: used, customPolygon: ring, save: !reopened
    });
    if (id !== latestScan.current) return; // the user has moved on
    if (problem && ring && reopened) {
      scan({ lat, lng, name, reopened });
      return;
    }
    setScanning(false);
    setDrawnRing(null);
    setError(problem);
    if (!data) {
      setMetrics(null); // an old result must not look like the answer for this roof
      return;
    }
    const result = { ...data, latitude: lat, longitude: lng };
    // The assumptions may have been changed while waiting
    const now = latestSettings.current;
    setMetrics(now === used ? result : recompute(result, result.total_area_m2, now));
  };

  const move = (to) => {
    setStarted(true);
    setGlobe(false);
    setDrawing(false);
    setView(to);
    setGoTo({ ...to });
    window.scrollTo({ top: 0, behavior: 'instant' });
  };

  const find = async (query) => {
    setFinding(true);
    setError(null);
    try {
      const found = await findPlace(query);
      clearResult();
      setPlace(found);
      move({ lat: found.lat, lng: found.lng, zoom: 19 });
    } catch (err) {
      setError(err.message);
    }
    setFinding(false);
  };

  const tryRoof = (roof) => {
    setPlace(roof);
    move({ lat: roof.lat, lng: roof.lng, zoom: 19 });
    scan(roof);
  };

  const finishDrawing = (ring) => {
    const corners = ring.slice(0, -1);
    const at = {
      lat: corners.reduce((sum, p) => sum + p[1], 0) / corners.length,
      lng: corners.reduce((sum, p) => sum + p[0], 0) / corners.length
    };
    scan({ ...at, name: nameOf(at), ring });
  };

  // A corner is being dragged: update the figures straight away
  const edit = (ring) => setMetrics((prev) => prev && {
    ...recompute(prev, calculateGeodesicArea(ring, ring[0][1]), settings),
    warning: null,
    rooftop_polygon_geojson: {
      type: 'FeatureCollection',
      features: [{ type: 'Feature', id: 'roof-1', properties: { id: 'roof-1' }, geometry: { type: 'Polygon', coordinates: [ring] } }]
    }
  });

  // The corner was let go: have the server check and save the new outline
  const saveEdit = async (ring) => {
    setError(null);
    const { error: problem } = await estimateSolar({
      latitude: metrics.latitude, longitude: metrics.longitude, zoom: view.zoom,
      address: metrics.address, settings, customPolygon: ring
    });
    if (problem) setError(problem);
  };

  const changeSettings = (next) => {
    setSettings(next);
    setMetrics((prev) => prev && recompute(prev, prev.total_area_m2, next));
  };

  const openScan = (saved) => {
    const ring = ringOf(saved);
    const at = { name: saved.address, lat: saved.latitude, lng: saved.longitude };
    setDialog(null);
    clearResult();
    setPlace(at);
    move({ lat: at.lat, lng: at.lng, zoom: 19 });
    if (saved.system_capacity_kw && ring) {
      setMetrics(saved);
      setSettings((s) => ({
        ...s,
        panelEfficiency: saved.panel_efficiency,
        performanceRatio: saved.performance_ratio,
        ...(saved.currency_code === 'INR' && { electricityRate: saved.electricity_rate, costPerKwp: saved.cost_per_kwp })
      }));
    } else {
      // Saved before full results were kept: measure the saved outline, or scan again
      scan({ ...at, ring, reopened: true });
    }
  };

  const goHome = () => {
    clearResult();
    setGlobe(false);
    setDrawing(false);
    setStarted(false);
    window.scrollTo({ top: 0, behavior: 'instant' });
  };

  const shownRing = scanning ? drawnRing : ringOf(metrics);

  return (
    <>
      <div className="app">
        <div className={started ? 'tool' : 'opening'}>
          <TopBar onHome={goHome} onOpenHistory={() => setDialog('history')} onOpenUpload={() => setDialog('upload')}>
            {started && <SearchForm onFind={find} finding={finding} label="Find" />}
          </TopBar>
          {!started && (
            <Start onFind={find} finding={finding} error={error} onTry={tryRoof} onOpenMap={() => { setError(null); move({ ...HOME, zoom: 18 }); }} />
          )}
          {started && (
            <>
              <ResultSheet
                metrics={metrics}
                error={error}
                scanning={scanning}
                drawing={drawing}
                settings={settings}
                onSettings={changeSettings}
                onResetSettings={() => changeSettings(DEFAULT_SETTINGS)}
                onTry={tryRoof}
                onDismissError={() => setError(null)}
              />
              <div className="stage">
                {globe && (
                  <Suspense fallback={<div className="globe" />}>
                    <Globe
                      start={view}
                      onOpen={(at) => { clearResult(); move({ ...at, zoom: 17 }); }}
                      onClose={() => move({ ...view, zoom: Math.max(view.zoom, 5) })}
                    />
                  </Suspense>
                )}
                {!globe && in3d && (
                  <Suspense fallback={<div className="roof-day" />}>
                    <RoofDay ring={shownRing} metrics={metrics} />
                  </Suspense>
                )}
                {!globe && !in3d && (
                  <MapView
                    start={view}
                    goTo={goTo}
                    roof={shownRing}
                    panelCount={scanning ? 0 : metrics?.estimated_panels || 0}
                    drawing={drawing}
                    scanning={scanning}
                    onMove={setView}
                    onZoomedOut={() => setGlobe(true)}
                    onDrawn={finishDrawing}
                    onCancelDraw={() => setDrawing(false)}
                    onEdit={edit}
                    onEditEnd={saveEdit}
                  />
                )}
                {!globe && !drawing && (
                  <div className="map-tools">
                    {shownRing && !scanning ? (
                      <div className="switch" role="group" aria-label="View">
                        <button type="button" aria-pressed={!in3d} onClick={() => setIn3d(false)}>Satellite</button>
                        <button type="button" aria-pressed={in3d} onClick={() => setIn3d(true)}>In the sun</button>
                      </div>
                    ) : (
                      <button type="button" className="button" disabled={scanning} onClick={() => setGlobe(true)}>Globe</button>
                    )}
                  </div>
                )}
                {!globe && !drawing && !in3d && (
                  <div className="map-actions">
                    <button type="button" className="button button-primary" disabled={scanning} onClick={() => scan({ lat: view.lat, lng: view.lng, name: nameOf(view) })}>
                      {scanning ? 'Measuring…' : 'Scan roof'}
                    </button>
                    <button type="button" className="button" disabled={scanning} onClick={() => { setError(null); setDrawing(true); }}>Draw roof</button>
                  </div>
                )}
              </div>
            </>
          )}
        </div>
        <Method metrics={metrics} />
        {dialog === 'history' && <HistoryDialog scans={scans} onOpen={openScan} onClose={() => setDialog(null)} />}
        {dialog === 'upload' && (
          <UploadDialog
            onMeasure={(file, pixelResolution) => segmentUploadedImage(file, { ...settings, pixelResolution })}
            onClose={() => setDialog(null)}
          />
        )}
      </div>
      {metrics && ringOf(metrics) && <PrintReport metrics={metrics} ring={ringOf(metrics)} />}
    </>
  );
}
