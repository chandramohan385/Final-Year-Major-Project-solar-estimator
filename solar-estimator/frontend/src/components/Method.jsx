import React from 'react';
import { number, years } from '../utils/format.js';
import { computeMetrics } from '../utils/solar.js';

const EXAMPLE = computeMetrics({
  totalArea: 115.3,
  lat: 17.3502,
  lng: 78.2864,
  ghi: 1957.3,
  settings: { panelEfficiency: 0.2, performanceRatio: 0.75, electricityRate: 7.5, costPerKwp: 55000 }
});

export default function Method({ metrics }) {
  const m = metrics || { ...EXAMPLE, solar_irradiance_kwh_m2: 1957.3, total_area_m2: 115.3 };
  return (
    <main id="method" className="method" tabIndex={-1}>
      <div className="method-intro">
        <h2>How the estimate is worked out</h2>
        <p>
          {metrics
            ? 'The figures below are for the roof you just measured.'
            : 'The figures below are for a 115 m² house in Chilkur village. Scan a roof and they change to yours.'}
        </p>
      </div>

      <ol className="steps">
        <li>
          <h3>Find the roof</h3>
          <p>The outline grows outwards from your target until the colours change, using a method called GrabCut. Water, trees and blank imagery are turned down. You can drag any corner to correct it.</p>
          <p className="sum"><b>{number(m.total_area_m2, 1)} m²</b> of roof</p>
        </li>
        <li>
          <h3>Set aside space for panels</h3>
          <p>Houses get a system sized for a household, because most of a terrace is used for other things. The share rises with roof size and reaches 70% at 1,000 m².</p>
          <p className="sum">{number(m.usable_area_m2, 1)} m² ÷ 2 m² each = <b>{number(m.estimated_panels)} {m.estimated_panels === 1 ? 'panel' : 'panels'}</b></p>
        </li>
        <li>
          <h3>Turn sunlight into electricity</h3>
          <p>System size times the year's sunlight, less what is lost to heat, dust and wiring.</p>
          <p className="sum">
            {number(m.system_capacity_kw, 2)} kW × {number(m.solar_irradiance_kwh_m2, 1)} × {number(m.performance_ratio, 2)} = <b>{number(m.annual_energy_kwh)} kWh a year</b>
          </p>
        </li>
        <li>
          <h3>Compare cost with savings</h3>
          <p>What you pay after any subsidy, divided by what you save on bills each year. The 25-year return also allows for panels fading 0.7% a year and 8% of savings going on upkeep.</p>
          <p className="sum">{number(m.net_cost)} ÷ {number(m.annual_savings)} = <b>{years(m.payback_years)}</b></p>
        </li>
      </ol>

      <div className="method-notes">
        <section>
          <h2>What it cannot see</h2>
          <p>Shade, roof slope, water tanks and how much weight the roof can carry are not measured. The outline can be wrong, most often on roofs that look like the ground beside them. Treat the result as a first look before a site visit.</p>
        </section>
        <section>
          <h2>Where the figures come from</h2>
          <ul>
            <li>Sunlight: <a href="https://power.larc.nasa.gov/">NASA POWER</a></li>
            <li>Satellite images: <a href="https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9">Esri World Imagery</a></li>
            <li>CO₂ from Indian grid electricity (0.675 kg per kWh in 2025–26): <a href="https://cea.nic.in/api/cdm-report-version/view-pdf/en/82">Central Electricity Authority, version 22</a></li>
            <li>Place search: <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a></li>
            <li>Electricity prices and installation costs are typical values. Put in your own for a better answer.</li>
          </ul>
        </section>
      </div>

      <footer className="credits">
        <p>High-Resolution Solar Rooftop Energy Potential Estimator</p>
        <p>Major project, Department of Artificial Intelligence, VJIT (Autonomous), Hyderabad, 2026–27</p>
      </footer>
    </main>
  );
}
