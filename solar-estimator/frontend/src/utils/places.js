export const HOME = { name: 'Central Hyderabad', lat: 17.385215, lng: 78.486523 };

export const ROOFS_TO_TRY = [
  { label: 'A house in Chilkur village', name: 'Chilkur village', lat: 17.3502, lng: 78.2864 },
  { label: 'A building in central Hyderabad', ...HOME },
  { label: 'An office block in HITEC City', name: 'HITEC City', lat: 17.448699, lng: 78.374586 }
];

/** Metres between two nearby points */
export function distance(a, b) {
  const dLat = (a.lat - b.lat) * 111320;
  const dLng = (a.lng - b.lng) * 111320 * Math.cos((a.lat * Math.PI) / 180);
  return Math.hypot(dLat, dLng);
}

/** Finds a place by name or by "lat, lng". Throws an Error with a message for the user. */
export async function findPlace(query) {
  const match = query.match(/^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/);
  if (match) {
    const [lat, lng] = [Number(match[1]), Number(match[2])];
    if (Math.abs(lat) > 85 || Math.abs(lng) > 180) {
      throw new Error('Those coordinates are off the map. Use latitude, then longitude.');
    }
    return { name: null, lat, lng };
  }

  let results;
  try {
    const res = await fetch(`https://nominatim.openstreetmap.org/search?format=json&limit=1&q=${encodeURIComponent(query)}`, {
      headers: { 'Accept-Language': 'en' }
    });
    if (!res.ok) throw new Error();
    results = await res.json();
  } catch {
    throw new Error('Place search is not responding. Move the map by hand, or enter coordinates.');
  }
  if (!results.length) throw new Error(`No place found for “${query}”. Try adding the city.`);
  const [first] = results;
  return { name: first.display_name.split(',').slice(0, 2).join(','), lat: Number(first.lat), lng: Number(first.lon) };
}
