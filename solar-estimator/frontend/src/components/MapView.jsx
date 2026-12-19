import React, { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { inside, layoutPanels } from '../utils/panels.js';

const toLatLngs = (ring) => ring.map(([lng, lat]) => [lat, lng]);
const sameRing = (a, b) => a?.length === b?.length && a.every((p, i) => p[0] === b[i][0] && p[1] === b[i][1]);
const calm = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const dot = (className) => L.divIcon({ className: `corner ${className}`, html: '<span></span>', iconSize: [22, 22] });

/**
 * Satellite map. `start` is only read when the map opens; move it later with `goTo`.
 * `roof` is a closed [[lng, lat], ...] ring.
 */
export default function MapView({
  start, goTo, roof, panelCount, drawing, scanning,
  onMove, onZoomedOut, onDrawn, onCancelDraw, onEdit, onEditEnd
}) {
  const boxRef = useRef(null);
  const mapRef = useRef(null);
  const shownRing = useRef(null);
  const roofLayer = useRef(null);
  const panelLayer = useRef(null);
  const [points, setPoints] = useState([]);
  const [centre, setCentre] = useState(start);

  // Leaflet keeps the handlers it was first given, so they read the current props from here
  const live = useRef({});
  live.current = { drawing, panelCount, onMove, onZoomedOut, onEdit, onEditEnd };

  useEffect(() => {
    const map = L.map(boxRef.current, {
      center: [start.lat, start.lng], zoom: start.zoom, minZoom: 3, maxZoom: 21,
      zoomControl: false, worldCopyJump: true
    });
    map.attributionControl.setPrefix(false);
    L.control.zoom({ position: 'bottomright' }).addTo(map);
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
      maxNativeZoom: 19, maxZoom: 21, attribution: 'Imagery: Esri, Maxar, Earthstar Geographics'
    }).addTo(map);

    map.on('moveend', () => {
      const c = map.getCenter().wrap();
      setCentre(c);
      live.current.onMove({ lat: c.lat, lng: c.lng, zoom: map.getZoom() });
    });
    map.on('zoomend', () => map.getZoom() <= 3 && live.current.onZoomedOut());
    map.on('click', (e) => {
      if (!live.current.drawing) {
        map.panTo(e.latlng, { animate: !calm() });
        return;
      }
      setPoints((prev) => {
        const last = prev[prev.length - 1];
        // The second half of a double-click lands on the same spot
        if (last && map.latLngToContainerPoint(last).distanceTo(e.containerPoint) < 5) return prev;
        return [...prev, [e.latlng.lat, e.latlng.lng]];
      });
    });

    const resize = new ResizeObserver(() => map.invalidateSize());
    resize.observe(boxRef.current);
    mapRef.current = map;
    return () => {
      resize.disconnect();
      map.off('moveend zoomend click'); // a move still in progress must not report back
      map.remove();
      mapRef.current = null;
      shownRing.current = null;
    };
  }, []);

  useEffect(() => {
    if (goTo) mapRef.current.setView([goTo.lat, goTo.lng], goTo.zoom, { animate: false });
  }, [goTo]);

  // ---- Drawing a roof by hand
  const finish = () => {
    const ring = points.map(([lat, lng]) => [lng, lat]);
    onDrawn([...ring, ring[0]]);
  };

  useEffect(() => {
    if (!drawing) setPoints([]);
    const zoom = mapRef.current.doubleClickZoom;
    drawing ? zoom.disable() : zoom.enable();
  }, [drawing]);

  useEffect(() => {
    if (!drawing) return undefined;
    const onKey = (e) => {
      if (e.target.closest?.('input, select, button, dialog')) return;
      if (e.key === 'Escape') onCancelDraw();
      if (e.key === 'Enter' && points.length >= 3) finish();
      if (e.key === 'Backspace') setPoints((prev) => prev.slice(0, -1));
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  });

  useEffect(() => {
    if (!drawing || points.length === 0) return undefined;
    const map = mapRef.current;
    const layer = L.layerGroup().addTo(map);
    L.polyline(points, { className: 'roof-casing', interactive: false }).addTo(layer);
    L.polyline(points, { className: 'roof-line', interactive: false }).addTo(layer);
    const guide = L.polyline([], { className: 'roof-guide', interactive: false }).addTo(layer);
    points.forEach((point, i) => {
      const canClose = i === 0 && points.length >= 3;
      const marker = L.marker(point, { icon: dot(canClose ? 'corner-close' : ''), keyboard: false, interactive: canClose }).addTo(layer);
      if (canClose) {
        marker.bindTooltip('Click to finish', { direction: 'top', offset: [0, -10] });
        marker.on('click', finish);
      }
    });
    const follow = (e) => guide.setLatLngs([points[points.length - 1], e.latlng]);
    map.on('mousemove', follow);
    return () => {
      map.off('mousemove', follow);
      layer.remove();
    };
  }, [drawing, points]);

  // ---- The measured roof, its panels and its draggable corners
  const drawPanels = () => {
    panelLayer.current?.setLatLngs(layoutPanels(shownRing.current, live.current.panelCount).map((p) => [toLatLngs(p)]));
  };

  useEffect(() => {
    const map = mapRef.current;
    const ring = drawing ? null : roof;
    if (ring && sameRing(ring, shownRing.current)) return;

    roofLayer.current?.remove();
    roofLayer.current = null;
    panelLayer.current = null;
    shownRing.current = null;
    if (!ring) return;

    shownRing.current = ring.map((p) => [...p]);
    const layer = L.layerGroup().addTo(map);
    roofLayer.current = layer;
    const casing = L.polygon(toLatLngs(ring), { className: 'roof-casing', interactive: false }).addTo(layer);
    panelLayer.current = L.polygon([], { className: 'panels', interactive: false }).addTo(layer);
    const outline = L.polygon(toLatLngs(ring), { className: 'roof-line', interactive: false }).addTo(layer);
    drawPanels();

    ring.slice(0, -1).forEach(([lng, lat], i) => {
      const marker = L.marker([lat, lng], { icon: dot(''), draggable: true, keyboard: false }).addTo(layer);
      marker.on('drag', () => {
        const p = marker.getLatLng();
        const next = shownRing.current;
        next[i] = [p.lng, p.lat];
        if (i === 0) next[next.length - 1] = [p.lng, p.lat];
        casing.setLatLngs(toLatLngs(next));
        outline.setLatLngs(toLatLngs(next));
        live.current.onEdit(next.map((q) => [...q]));
      });
      marker.on('dragend', () => live.current.onEditEnd(shownRing.current.map((q) => [...q])));
    });
    map.fitBounds(outline.getBounds(), { maxZoom: 21, padding: [70, 70], animate: false });
  }, [roof, drawing]);

  // Runs after a corner is dragged too, because `roof` changes with every edit
  useEffect(drawPanels, [roof, panelCount]);

  // Hide the target while it would only cover the panels of the roof just measured
  const onRoof = roof && !scanning && inside(centre.lng, centre.lat, roof);

  return (
    <div className={`map ${drawing ? 'is-drawing' : ''}`}>
      <div ref={boxRef} className="map-canvas" role="application" aria-label="Satellite map" />
      {!drawing && (
        <svg className={`target ${scanning ? 'is-scanning' : ''} ${onRoof ? 'is-hidden' : ''}`} viewBox="-40 -40 80 80" aria-hidden="true">
          <circle className="target-casing" r="28" />
          <circle className="target-ring" r="28" />
          <path className="target-casing" d="M0-38v16M0 38V22M-38 0h16M38 0H22" />
          <path className="target-ring" d="M0-38v16M0 38V22M-38 0h16M38 0H22" />
          <circle className="target-dot" r="3.5" />
        </svg>
      )}
      {drawing && (
        <div className="map-actions">
          <button type="button" className="button button-primary" disabled={points.length < 3} onClick={finish}>
            Finish roof
          </button>
          <button type="button" className="button" disabled={points.length === 0} onClick={() => setPoints((prev) => prev.slice(0, -1))}>
            Undo corner
          </button>
          <button type="button" className="button" onClick={onCancelDraw}>Cancel</button>
        </div>
      )}
    </div>
  );
}
