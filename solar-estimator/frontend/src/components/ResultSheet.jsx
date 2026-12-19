import React from 'react';
import Assumptions from './Assumptions.jsx';
import { Ledger, PayAndSave, airRows, moneyRows, roofRows } from './Ledger.jsx';
import { number, years } from '../utils/format.js';
import { ROOFS_TO_TRY } from '../utils/places.js';

export default function ResultSheet({
  metrics: m, error, scanning, drawing, settings, onSettings, onResetSettings, onTry, onDismissError
}) {
  const result = m && !scanning && !drawing;

  let top;
  if (scanning) {
    top = <><h1 className="answer">Measuring the roof</h1><p>This takes a few seconds.</p></>;
  } else if (drawing) {
    top = (
      <>
        <h1 className="answer">Click each corner of the roof</h1>
        <p>Go around the edge in order. Press Finish roof when you reach the last corner.</p>
      </>
    );
  } else if (result) {
    top = (
      <>
        <h1 className="answer">
          <span>{m.estimated_panels === 1 ? 'One panel' : `${number(m.estimated_panels)} panels`},</span>{' '}
          <span>{m.payback_years < 25 ? `paid back in ${years(m.payback_years)}` : 'not paid back in 25 years'}</span>
        </h1>
        <PayAndSave metrics={m} />
      </>
    );
  } else {
    top = (
      <>
        <h1 className="answer">Put the target on your roof</h1>
        <p>Move the map until the target sits on the building, then press Scan roof.</p>
      </>
    );
  }

  return (
    <aside className="sheet" aria-label="Estimate">
      <div className="sheet-top" aria-live="polite">{top}</div>

      {error && !scanning && (
        <div className="message message-error" role="alert">
          <p>{error}</p>
          <button type="button" onClick={onDismissError}>Dismiss</button>
        </div>
      )}
      {result && m.warning && <div className="message"><p>{m.warning}</p></div>}

      {result && (
        <div className="sheet-body">
          <p className="place">{m.address}</p>
          <Ledger title="Roof and panels" rows={roofRows(m)} />
          <Ledger title="Money" rows={moneyRows(m)} />
          <Ledger title="Air" rows={airRows(m)} />
          <p className="note">
            {m.irradiance_source === 'NASA POWER'
              ? `Sunlight here is ${number(m.solar_irradiance_kwh_m2)} kWh per m² a year, from NASA POWER.`
              : `NASA's sunlight data could not be reached, so ${number(m.solar_irradiance_kwh_m2)} kWh per m² a year is a rough guess from latitude.`}
            {' '}Drag a corner on the map if the outline is off.
          </p>
          <Assumptions settings={settings} onChange={onSettings} onReset={onResetSettings} metrics={m} />
          <button type="button" className="button button-wide" onClick={() => window.print()}>Print this estimate</button>
        </div>
      )}

      {!result && !scanning && !drawing && (
        <div className="sheet-body">
          <h2 className="try-title">Or try one of these roofs</h2>
          <ul className="try">
            {ROOFS_TO_TRY.map((place) => (
              <li key={place.label}><button type="button" onClick={() => onTry(place)}>{place.label}</button></li>
            ))}
          </ul>
          <Assumptions settings={settings} onChange={onSettings} onReset={onResetSettings} />
        </div>
      )}
    </aside>
  );
}
