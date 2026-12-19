const LOCALES = { INR: 'en-IN' };

export const money = (value, currency) =>
  new Intl.NumberFormat(LOCALES[currency] || 'en-US', { style: 'currency', currency, maximumFractionDigits: 0 }).format(value);

/** Keeps the cents/paise: for unit prices */
export const price = (value, currency) =>
  new Intl.NumberFormat(LOCALES[currency] || 'en-US', { style: 'currency', currency, maximumFractionDigits: 2 }).format(value);

export const number = (value, digits = 0) =>
  new Intl.NumberFormat('en-IN', { maximumFractionDigits: digits }).format(value);

export const years = (value) => `${number(value, 1)} ${value === 1 ? 'year' : 'years'}`;

export const coords = (lat, lng) =>
  `${Math.abs(lat).toFixed(5)}° ${lat < 0 ? 'S' : 'N'}, ${Math.abs(lng).toFixed(5)}° ${lng < 0 ? 'W' : 'E'}`;
