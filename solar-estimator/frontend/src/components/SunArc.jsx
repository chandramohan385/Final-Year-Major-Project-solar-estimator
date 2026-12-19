import React, { useRef } from 'react';
import { clock, powerAt } from '../utils/sun.js';
import { number } from '../utils/format.js';

const RISE = 6;
const SET = 18;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

/** The sun's path from 6 am to 6 pm. Drag the sun, or use the arrow keys. */
export default function SunArc({ hour, onChange, annualKwh, south = false }) {
  const boxRef = useRef(null);
  // Looking south the day runs left to right; looking north (south of the equator) it runs right to left
  const side = south ? -1 : 1;
  const angle = ((hour - RISE) / (SET - RISE)) * Math.PI;
  const x = 50 - side * 44 * Math.cos(angle);
  const y = 100 - 82 * Math.sin(angle);

  const follow = (e) => {
    const r = boxRef.current.getBoundingClientRect();
    const across = (((e.clientX - r.left) / r.width) * 100 - 50) / -44 / side;
    const next = RISE + (Math.acos(clamp(across, -1, 1)) / Math.PI) * (SET - RISE);
    onChange(Math.round(next * 12) / 12);
  };

  const time = clock(hour);
  const power = `${number(powerAt(annualKwh, hour), annualKwh > 30000 ? 0 : 1)} kW`;
  return (
    <div ref={boxRef} className="sun-arc">
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
        <path d="M6 100A44 82 0 0 1 94 100" />
      </svg>
      <input
        type="range"
        min={RISE}
        max={SET}
        step={0.25}
        value={hour}
        aria-label="Time of day"
        aria-valuetext={`${time}, ${power}`}
        onChange={(e) => onChange(Number(e.target.value))}
      />
      <div
        className="sun"
        style={{ left: `${x}%`, top: `${y}%` }}
        onPointerDown={(e) => {
          e.preventDefault();
          e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={(e) => e.currentTarget.hasPointerCapture(e.pointerId) && follow(e)}
      />
      <p className={`sun-label ${x > 62 ? 'is-left' : ''}`} style={{ left: `${x}%`, top: `${y}%` }}>
        <b>{power}</b> at {time}
      </p>
    </div>
  );
}
