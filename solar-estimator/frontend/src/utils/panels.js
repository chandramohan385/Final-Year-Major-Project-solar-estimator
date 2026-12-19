/**
 * Places 1 m x 2 m panels inside a roof outline, so the map shows them at their true size.
 * The outline and the returned panels are [[lng, lat], ...] rings.
 */
const PANEL_W = 1;
const PANEL_H = 2;
const GAP = 0.02;

export function inside(x, y, poly) {
  let hit = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) hit = !hit;
  }
  return hit;
}

function fits(x, y, w, h, poly) {
  // Corners and edge midpoints must be on the roof, and no roof corner may poke into the panel
  for (const fx of [0, 0.5, 1]) {
    for (const fy of [0, 0.5, 1]) {
      if (!inside(x + fx * w, y + fy * h, poly)) return false;
    }
  }
  return !poly.some(([px, py]) => px > x && px < x + w && py > y && py < y + h);
}

export function layoutPanels(ring, count) {
  if (!ring || ring.length < 4 || count < 1) return [];
  const [lng0, lat0] = ring[0];
  const rad = (lat0 * Math.PI) / 180;
  const mLat = 111132.954 - 559.822 * Math.cos(2 * rad) + 1.175 * Math.cos(4 * rad);
  const mLng = 111412.84 * Math.cos(rad) - 93.5 * Math.cos(3 * rad);
  const pts = ring.slice(0, -1).map(([lng, lat]) => [(lng - lng0) * mLng, (lat - lat0) * mLat]);

  // Line the rows up with the longest edge
  let longest = 0;
  let angle = 0;
  pts.forEach(([x, y], i) => {
    const [nx, ny] = pts[(i + 1) % pts.length];
    const length = Math.hypot(nx - x, ny - y);
    if (length > longest) {
      longest = length;
      angle = Math.atan2(ny - y, nx - x);
    }
  });
  const cos = Math.cos(angle);
  const sin = Math.sin(angle);
  const poly = pts.map(([x, y]) => [x * cos + y * sin, -x * sin + y * cos]);
  const xs = poly.map((p) => p[0]);
  const ys = poly.map((p) => p[1]);
  const [minX, maxX, minY, maxY] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];

  // Try both panel directions and a few starting offsets; keep the arrangement that fits most
  const shifts = (maxX - minX) * (maxY - minY) > 4000 ? [0] : [0, 0.25, 0.5, 0.75];
  let best = [];
  for (const [w, h] of [[PANEL_W, PANEL_H], [PANEL_H, PANEL_W]]) {
    for (const sx of shifts) {
      for (const sy of shifts) {
        const cells = [];
        for (let y = minY + sy * h; y + h <= maxY; y += h + GAP) {
          for (let x = minX + sx * w; x + w <= maxX; x += w + GAP) {
            if (fits(x, y, w, h, poly)) cells.push([x, y, w, h]);
          }
        }
        if (cells.length > best.length) best = cells;
      }
    }
  }

  // Fill whole rows outward from the middle of the roof
  const midX = (minX + maxX) / 2;
  const midY = (minY + maxY) / 2;
  const rowGap = ([, y, , h]) => Math.round(Math.abs(y + h / 2 - midY) * 100);
  best.sort((a, b) => rowGap(a) - rowGap(b) || a[1] - b[1] || Math.abs(a[0] + a[2] / 2 - midX) - Math.abs(b[0] + b[2] / 2 - midX));

  return best.slice(0, count).map(([x, y, w, h]) =>
    [[x, y], [x + w, y], [x + w, y + h], [x, y + h]].map(([u, v]) => [
      lng0 + (u * cos - v * sin) / mLng,
      lat0 + (u * sin + v * cos) / mLat
    ])
  );
}
