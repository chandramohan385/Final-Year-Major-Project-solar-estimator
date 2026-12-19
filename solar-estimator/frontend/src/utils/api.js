const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? `${import.meta.env.VITE_API_BASE_URL.replace(/\/+$/, '')}/api/v1`
  : 'http://localhost:8000/api/v1';

// Turns a failed response into a message worth showing to the user
async function readError(response) {
  const body = await response.json().catch(() => null);
  if (typeof body?.detail === 'string') return body.detail;
  if (Array.isArray(body?.detail)) return body.detail.map((d) => `${d.loc?.at(-1)}: ${d.msg}`).join('; ');
  return `The server returned an error (${response.status}).`;
}

// fetch() rejects with a TypeError only when the server cannot be reached
const describe = (err) =>
  err instanceof TypeError ? 'Cannot reach the analysis server. Check that the backend is running, then try again.' : err.message;

/** Measures a roof. Resolves to { data, error }, where one of the two is null. */
export async function estimateSolar({ latitude, longitude, zoom, address, settings, customPolygon = null, save = true }) {
  try {
    const response = await fetch(`${API_BASE}/estimate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        latitude,
        longitude,
        zoom: Math.round(zoom),
        address,
        panel_efficiency: settings.panelEfficiency,
        performance_ratio: settings.performanceRatio,
        electricity_rate: settings.electricityRate,
        cost_per_kwp: settings.costPerKwp,
        custom_polygon: customPolygon,
        save
      })
    });
    if (!response.ok) throw new Error(await readError(response));
    return { data: await response.json(), error: null };
  } catch (err) {
    return { data: null, error: describe(err) };
  }
}

/** Measures an uploaded photo. Throws an Error whose message can be shown to the user. */
export async function segmentUploadedImage(file, settings) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('panel_efficiency', settings.panelEfficiency);
  formData.append('performance_ratio', settings.performanceRatio);
  formData.append('electricity_rate', settings.electricityRate);
  formData.append('cost_per_kwp', settings.costPerKwp);
  formData.append('pixel_resolution_m', settings.pixelResolution);
  try {
    const response = await fetch(`${API_BASE}/segment-image`, { method: 'POST', body: formData });
    if (!response.ok) throw new Error(await readError(response));
    return await response.json();
  } catch (err) {
    throw new Error(describe(err));
  }
}

/** Past scans, newest first, or null when the server cannot be reached. */
export async function fetchSavedReports() {
  try {
    const response = await fetch(`${API_BASE}/reports`);
    return response.ok ? (await response.json()).scans : null;
  } catch {
    return null;
  }
}
