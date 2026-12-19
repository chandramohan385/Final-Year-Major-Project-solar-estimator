import React from 'react';
import RoofPlan from './RoofPlan.jsx';
import { Ledger, airRows, moneyRows, roofRows } from './Ledger.jsx';
import { coords, number, price, years } from '../utils/format.js';

/** Hidden on screen; this is the only thing that prints once a roof has been measured. */
export default function PrintReport({ metrics: m, ring }) {
  const where = coords(m.latitude, m.longitude);
  return (
    <article className="print-report">
      <h1>Rooftop solar estimate</h1>
      <p>
        {m.address !== where && <>{m.address}<br /></>}
        {where}<br />
        {new Intl.DateTimeFormat('en-IN', { dateStyle: 'long' }).format(new Date())}
      </p>
      <div className="print-columns">
        <RoofPlan ring={ring} count={m.estimated_panels} />
        <div>
          <Ledger title="Roof and panels" rows={roofRows(m)} />
          <Ledger title="Money" rows={[...moneyRows(m), ['Paid back in', years(m.payback_years), 'total']]} />
          <Ledger title="Air" rows={airRows(m)} />
        </div>
      </div>
      <Ledger
        title="Assumptions"
        rows={[
          [`Sunlight (${m.irradiance_source})`, `${number(m.solar_irradiance_kwh_m2)} kWh per m² a year`],
          ['Electricity price', `${price(m.electricity_rate, m.currency_code)} per kWh`],
          ['Installation cost', `${price(m.cost_per_kwp, m.currency_code)} per kW`],
          ['Output left after losses', `${number(m.performance_ratio * 100)}%`],
          ['CO₂ from grid electricity', `${m.co2_factor_used} kg per kWh`]
        ]}
      />
      <p>This is an estimate from satellite imagery. It does not check shade, roof strength or wiring, so get a site visit before buying.</p>
    </article>
  );
}
