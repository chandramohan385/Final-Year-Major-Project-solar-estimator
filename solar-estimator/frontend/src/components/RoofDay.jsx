import React, { useMemo, useState } from 'react';
import RoofScene from './RoofScene.jsx';
import SunArc from './SunArc.jsx';
import { layoutPanels } from '../utils/panels.js';
import { skyAt } from '../utils/sun.js';

/** The measured roof through an average day. */
export default function RoofDay({ ring, metrics: m }) {
  const [hour, setHour] = useState(10);
  const { outline, panels } = useMemo(() => {
    const lngs = ring.map((p) => p[0]);
    const lats = ring.map((p) => p[1]);
    const lng0 = (Math.min(...lngs) + Math.max(...lngs)) / 2;
    const lat0 = (Math.min(...lats) + Math.max(...lats)) / 2;
    const perLng = 111320 * Math.cos((lat0 * Math.PI) / 180);
    const metres = ([lng, lat]) => [(lng - lng0) * perLng, (lat - lat0) * 110900];
    return {
      outline: ring.slice(0, -1).map(metres),
      panels: layoutPanels(ring, m.estimated_panels).map((p) => p.map(metres))
    };
  }, [ring, m.estimated_panels]);

  const south = m.latitude < 0;
  return (
    <div className="roof-day" style={{ '--sky': skyAt(hour) }}>
      <SunArc hour={hour} onChange={setHour} annualKwh={m.annual_energy_kwh} south={south} />
      <RoofScene
        outline={outline}
        panels={panels}
        height={m.total_area_m2 > 250 ? 9 : 6}
        lat={m.latitude}
        hour={hour}
        label={`Your roof with ${m.estimated_panels} solar panels`}
      />
      <p className="scene-note">
        Drag the sun. This is an average day, looking {south ? 'north' : 'south'}. The roof shape is measured; the building's height is a guess.
      </p>
    </div>
  );
}
