import React from 'react';
import Assumptions from './Assumptions.jsx';
import { Ledger, PaybackCells, airRows, moneyRows, roofRows } from './Ledger.jsx';
import { number, years } from '../utils/format.js';
import { ROOFS_TO_TRY } from '../utils/places.js';

function Answer({ metrics: m }) {
  const one = m.estimated_panels === 1;
  return (
    <>
      <h2 className="answer">
        <span>{one ? 'One panel suits' : `${number(m.estimated_panels)} panels suit`} this roof.</span>{' '}
        <span>
          {m.payback_years < 25
            ? `Paid back in ${years(m.payback_years)}.`
            : 'The savings would not cover the cost in 25 years.'}
        </span>
      </h2>
      <PaybackCells paybackYears={m.payback_years} />
    </>
  );
}

export default function ResultSheet({
  metrics, error, scanning, drawing, settings, onSettings, onResetSettings, onTry, onDismissError
}) {
  const result = metrics && !scanning && !drawing;

  let top;
  if (scanning) {
    top = <><h2 className="answer">Measuring the roof</h2><p>This takes a few seconds.</p></>;
  } else if (drawing) {
    top = (
      <>
        <h2 className="answer">Click each corner of the roof</h2>
        <p>Go around the edge in order. Press Finish roof when you reach the last corner.</p>
      </>
    );
  } else if (result) {
    top = <Answer metrics={metrics} />;
  } else {
    top = (
      <>
        <h2 className="answer">What could solar earn on your roof?</h2>
        <p>Find your building, put the target on its roof and scan it.</p>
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
      {result && metrics.warning && <div className="message"><p>{metrics.warning}</p></div>}

      {result && (
        <div className="sheet-body">
          <p className="place">{metrics.address}</p>
          <Ledger title="Roof and panels" rows={roofRows(metrics)} />
          <Ledger title="Money" rows={moneyRows(metrics)} />
          <Ledger title="Air" rows={airRows(metrics)} />
          <p className="note">
            {metrics.irradiance_source === 'NASA POWER'
              ? `Sunlight here is ${number(metrics.solar_irradiance_kwh_m2)} kWh per m² a year, from NASA POWER.`
              : `NASA's sunlight data could not be reached, so ${number(metrics.solar_irradiance_kwh_m2)} kWh per m² a year is a rough guess from latitude.`}
            {' '}Drag a corner on the map if the outline is off.
          </p>
          <Assumptions settings={settings} onChange={onSettings} onReset={onResetSettings} metrics={metrics} />
          <button type="button" className="button button-wide" onClick={() => window.print()}>Print this estimate</button>
        </div>
      )}

      {!result && !scanning && !drawing && (
        <div className="sheet-body">
          <h3 className="try-title">Or try one of these roofs</h3>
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
