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

/** What you pay beside what it saves over 25 years, as two bars on one scale. */
export function PayAndSave({ metrics: m }) {
  const saved = m.net_cost * (1 + m.roi_percentage / 100);
  const most = Math.max(saved, m.net_cost);
  return (
    <dl className="bars">
      {[['You pay', m.net_cost, 'pay'], ['It saves in 25 years', saved, 'save']].map(([label, value, kind]) => (
        <div key={kind}>
          <dt>{label}</dt>
          <dd>{money(value, m.currency_code)}</dd>
          <span className={`bar bar-${kind}`} style={{ width: `${(value / most) * 100}%` }} aria-hidden="true" />
        </div>
      ))}
    </dl>
  );
}
