import React from 'react';
import { money, number } from '../utils/format.js';

export function Ledger({ title, rows }) {
  return (
    <section className="ledger">
      <h3>{title}</h3>
      <dl>
        {rows.filter(Boolean).map(([label, value, kind]) => (
          <div key={label} className={kind ? `ledger-${kind}` : undefined}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

export const roofRows = (m) => [
  ['Roof area', `${number(m.total_area_m2, 1)} m²`],
  ['Area set aside for panels', `${number(m.usable_area_m2, 1)} m²`],
  ['Panels', `${number(m.estimated_panels)} × ${number(m.panel_efficiency * 2000)} W`],
  ['System size', `${number(m.system_capacity_kw, 2)} kW`],
  ['Electricity each year', `${number(m.annual_energy_kwh)} kWh`, 'total']
];

export const moneyRows = (m) => [
  ['Cost to install', money(m.estimated_cost, m.currency_code)],
  m.subsidy_amount > 0 && [
    m.currency_code === 'INR' ? 'PM Surya Ghar subsidy' : 'Assumed 30% support',
    `−${money(m.subsidy_amount, m.currency_code)}`
  ],
  ['You pay', money(m.net_cost, m.currency_code), 'total'],
  ['Saved on bills each year', money(m.annual_savings, m.currency_code)],
  ['Return over 25 years', `${number(m.roi_percentage)}%`]
];

export const airRows = (m) => [
  ['CO₂ avoided each year', `${number(m.carbon_offset_tons, 2)} tonnes`],
  ['Same as the yearly uptake of', `${number(m.trees_equivalent)} trees`]
];

/** The panels' 25-year life as 25 cells: pale until the cost is recovered, solid after. */
export function PaybackCells({ paybackYears }) {
  return (
    <figure className="payback">
      <div className="payback-cells" aria-hidden="true">
        {Array.from({ length: 25 }, (_, year) => {
          const earning = Math.min(1, Math.max(0, year + 1 - paybackYears));
          return <span key={year} style={{ '--earning': `${earning * 100}%` }} />;
        })}
      </div>
      <figcaption>
        {paybackYears < 25
          ? 'Each cell is one year of the panels’ 25-year life. Blue means the cost is already paid back.'
          : 'Each cell is one year of the panels’ 25-year life. They do not pay back their cost in that time.'}
      </figcaption>
    </figure>
  );
}
