import React from 'react';
import { layoutPanels } from '../utils/panels.js';

/** Scale drawing of the roof, north up. */
export default function RoofPlan({ ring, count }) {
  const [lng0, lat0] = ring[0];
  const mLng = 111320 * Math.cos((lat0 * Math.PI) / 180);
  const xy = ([lng, lat]) => [(lng - lng0) * mLng, (lat0 - lat) * 110900];
  const pts = ring.map(xy);
  const xs = pts.map((p) => p[0]);
  const ys = pts.map((p) => p[1]);
  const [x, y] = [Math.min(...xs), Math.min(...ys)];
  const [w, h] = [Math.max(...xs) - x, Math.max(...ys) - y];
  const pad = Math.max(w, h) * 0.06;
  const bar = [50, 20, 10, 5, 2, 1].find((m) => m <= w * 0.6) || 1;
  const line = Math.max(w, h) / 200;
  const path = (points) => `M${points.map((p) => p.join(' ')).join('L')}Z`;
  return (
    <svg className="plan" viewBox={`${x - pad} ${y - pad} ${w + pad * 2} ${h + pad * 4}`} role="img" aria-label="Roof outline with panels, drawn to scale">
      <path d={path(pts)} fill="none" stroke="#16243A" strokeWidth={line * 2} />
      {layoutPanels(ring, count).map((p, i) => (
        <path key={i} d={path(p.map(xy))} fill="#1D4482" stroke="#fff" strokeWidth={line / 2} />
      ))}
      <path d={`M${x} ${y + h + pad * 1.6}h${bar}`} stroke="#16243A" strokeWidth={line * 2} />
      <text x={x} y={y + h + pad * 2.7} fontSize={pad * 0.9} fill="#16243A">{bar} m, north is up</text>
    </svg>
  );
}
