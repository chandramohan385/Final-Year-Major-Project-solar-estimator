// The sun on an average day (equinox): up from 6 am to 6 pm solar time.
const DAY_HOURS = 24 / Math.PI; // area under the half-sine of a 12-hour day, in hours at peak

/** Direction to the sun as [east, up, north] */
export function sunDirection(lat, hour) {
  const h = ((hour - 12) * Math.PI) / 12;
  const phi = (lat * Math.PI) / 180;
  return [-Math.sin(h), Math.cos(phi) * Math.cos(h), -Math.sin(phi) * Math.cos(h)];
}

/** Output in kW at an hour, shaped so that the whole day adds up to a 365th of the year */
export function powerAt(annualKwh, hour) {
  return Math.max(0, Math.cos(((hour - 12) * Math.PI) / 12)) * (annualKwh / 365 / DAY_HOURS);
}

export function clock(hour) {
  const minutes = Math.round(hour * 60);
  const h = Math.floor(minutes / 60);
  return `${h % 12 || 12}:${String(minutes % 60).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`;
}

const SKY = [
  [6, [247, 178, 164]], [7.25, [250, 208, 190]], [8.25, [222, 220, 236]], [9.5, [184, 222, 240]],
  [14, [160, 211, 238]], [15.5, [200, 206, 240]], [16.75, [250, 200, 186]], [18, [238, 152, 160]]
];

export function skyAt(hour) {
  const i = Math.max(1, SKY.findIndex(([h]) => h >= hour));
  const [h0, a] = SKY[i - 1];
  const [h1, b] = SKY[i];
  const t = Math.min(1, Math.max(0, (hour - h0) / (h1 - h0)));
  return `rgb(${a.map((v, k) => Math.round(v + (b[k] - v) * t)).join(' ')})`;
}
