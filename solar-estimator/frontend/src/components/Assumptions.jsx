import React, { useEffect, useState } from 'react';
import { price } from '../utils/format.js';

const STATES = [
  ['Andhra Pradesh', 7.25], ['Delhi', 8], ['Gujarat', 6.5], ['Karnataka', 7], ['Maharashtra', 8.5],
  ['Rajasthan', 7.5], ['Tamil Nadu', 6.8], ['Telangana', 7.5], ['Uttar Pradesh', 7.5]
];

/** Passes a value on only while it is in range, so half-typed numbers never reach the model. */
function NumberField({ label, unit, value, min, max, step, onChange }) {
  const [text, setText] = useState(String(value));
  useEffect(() => {
    setText((prev) => (Number(prev) === value ? prev : String(value)));
  }, [value]);
  const isValid = (t) => t.trim() !== '' && Number(t) >= min && Number(t) <= max;
  return (
    <label className="field">
      <span>{label}</span>
      <span className="field-input">
        <input
          type="number"
          inputMode="decimal"
          min={min}
          max={max}
          step={step}
          value={text}
          aria-invalid={!isValid(text)}
          onChange={(e) => {
            setText(e.target.value);
            if (isValid(e.target.value)) onChange(Number(e.target.value));
          }}
          onBlur={() => setText(String(value))}
        />
        <span>{unit}</span>
      </span>
      {!isValid(text) && <span className="field-error" role="alert">Enter {min} to {max}</span>}
    </label>
  );
}

export default function Assumptions({ settings, onChange, onReset, metrics }) {
  const set = (patch) => onChange({ ...settings, ...patch });
  const abroad = metrics && metrics.currency_code !== 'INR';
  return (
    <details className="assumptions">
      <summary>Change the assumptions</summary>
      {abroad ? (
        <p className="note">
          Outside India the estimate uses {price(metrics.electricity_rate, metrics.currency_code)} per kWh
          and {price(metrics.cost_per_kwp, metrics.currency_code)} per kW. These are rough regional figures.
        </p>
      ) : (
        <>
          <label className="field">
            <span>State (sets a typical electricity price)</span>
            <select
              value={settings.state}
              onChange={(e) => set({ state: e.target.value, electricityRate: STATES.find(([s]) => s === e.target.value)[1] })}
            >
              {STATES.map(([state]) => <option key={state}>{state}</option>)}
            </select>
          </label>
          <NumberField label="Electricity price" unit="₹ per kWh" value={settings.electricityRate} min={1} max={30} step={0.05} onChange={(v) => set({ electricityRate: v })} />
          <NumberField label="Installation cost" unit="₹ per kW" value={settings.costPerKwp} min={20000} max={200000} step={500} onChange={(v) => set({ costPerKwp: v })} />
        </>
      )}
      <NumberField label="Panel efficiency" unit="%" value={Math.round(settings.panelEfficiency * 1000) / 10} min={10} max={30} step={0.5} onChange={(v) => set({ panelEfficiency: v / 100 })} />
      <NumberField label="Output left after heat, dust and wiring losses" unit="%" value={Math.round(settings.performanceRatio * 1000) / 10} min={40} max={95} step={1} onChange={(v) => set({ performanceRatio: v / 100 })} />
      <button type="button" className="button" onClick={onReset}>Reset assumptions</button>
    </details>
  );
}
