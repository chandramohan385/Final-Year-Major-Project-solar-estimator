import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
import SearchForm from './SearchForm.jsx';
import SunArc from './SunArc.jsx';
import { EXAMPLE } from '../utils/example.js';
import { ROOFS_TO_TRY } from '../utils/places.js';
import { skyAt } from '../utils/sun.js';

const RoofScene = lazy(() => import('./RoofScene.jsx'));

const HOUSE = [[-5, -4.5], [5, -4.5], [5, 4.5], [-5, 4.5]];
// Seven panels in two rows, clear of the stair room
const PANELS = [[-1.2, -3.6], [0, -3.6], [1.2, -3.6], [2.4, -3.6], [0, -1.2], [1.2, -1.2], [2.4, -1.2]].map(
  ([x, n]) => [[x, n], [x + 1, n], [x + 1, n + 2], [x, n + 2]]
);
const MORNING = 9.75;

export default function Start({ onFind, finding, error, onTry, onOpenMap }) {
  const [hour, setHour] = useState(6.25);
  const frame = useRef(0);

  // The sun comes up once, when the page opens
  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setHour(MORNING);
      return undefined;
    }
    const began = performance.now();
    const rise = (now) => {
      const t = Math.min(1, Math.max(0, now - began) / 2600);
      setHour(6.25 + (MORNING - 6.25) * (1 - (1 - t) ** 3));
      if (t < 1) frame.current = requestAnimationFrame(rise);
    };
    frame.current = requestAnimationFrame(rise);
    return () => cancelAnimationFrame(frame.current);
  }, []);

  const moveSun = (next) => {
    cancelAnimationFrame(frame.current);
    setHour(next);
  };

  return (
    <section className="start" style={{ '--sky': skyAt(hour) }}>
      <div className="start-words">
        <h1>What could the sun earn on your roof?</h1>
        <p className="start-lead">Find your building. We measure its roof from satellite images and work out the panels, the power and the payback.</p>
        <SearchForm onFind={onFind} finding={finding} label="Find my roof" />
        {error && <p className="start-error" role="alert">{error}</p>}
        <p className="start-try">
          Or try a roof in{' '}
          {ROOFS_TO_TRY.map((place) => (
            <React.Fragment key={place.label}>
              <button type="button" onClick={() => onTry(place)}>{place.name}</button>,{' '}
            </React.Fragment>
          ))}
          or <button type="button" onClick={onOpenMap}>open the map</button>.
        </p>
      </div>
      <div className="start-scene">
        <SunArc hour={hour} onChange={moveSun} annualKwh={EXAMPLE.annual_energy_kwh} />
        <Suspense fallback={<div className="roof-scene" />}>
          <RoofScene
            outline={HOUSE}
            panels={PANELS}
            height={6.3}
            lat={17.35}
            hour={hour}
            furnished
            label="A pink two-storey house with seven solar panels on its terrace"
          />
        </Suspense>
        <p className="scene-note">Drag the sun. Seven panels, on an average day in Hyderabad.</p>
      </div>
    </section>
  );
}
