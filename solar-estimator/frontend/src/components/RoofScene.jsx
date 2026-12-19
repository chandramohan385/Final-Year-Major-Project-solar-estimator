import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { sunDirection } from '../utils/sun.js';

const COLOURS = {
  wall: 0xf291a5, trim: 0xfff8f4, floor: 0xf3ece8, panel: 0x23408e, ground: 0xa8d8bc,
  shutter: 0x2c9c94, door: 0xc4265b, room: 0xffd56b, tank: 0x2b2833, trunk: 0x9a7358, leaf: 0x3d9b6c
};

const paint = (color) => new THREE.MeshStandardMaterial({ color, roughness: 0.85 });

// Scene axes: x is east, y is up, z is south. Sizes are in metres.
function box(parent, material, [w, h, d], [x, y, z], turn = 0) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
  mesh.position.set(x, y, z);
  mesh.rotation.y = turn;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

function building(scene, outline, height) {
  const shape = new THREE.Shape(outline.map(([x, n]) => new THREE.Vector2(x, n)));
  const solid = new THREE.ExtrudeGeometry(shape, { depth: height, bevelEnabled: false });
  solid.rotateX(-Math.PI / 2);
  const body = new THREE.Mesh(solid, [paint(COLOURS.floor), paint(COLOURS.wall)]);
  body.castShadow = true;
  body.receiveShadow = true;
  scene.add(body);

  // Parapet: a low wall along every edge of the terrace
  const trim = paint(COLOURS.trim);
  outline.forEach(([x, n], i) => {
    const [x2, n2] = outline[(i + 1) % outline.length];
    const length = Math.hypot(x2 - x, n2 - n);
    if (length < 0.05) return;
    box(scene, trim, [length + 0.16, 0.6, 0.16], [(x + x2) / 2, height + 0.3, -(n + n2) / 2], Math.atan2(n2 - n, x2 - x));
  });
}

function solarPanels(scene, panels, height) {
  if (!panels.length) return;
  const frame = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), paint(COLOURS.trim), panels.length);
  const glass = new THREE.InstancedMesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial({ color: COLOURS.panel, roughness: 0.25, metalness: 0.15 }),
    panels.length
  );
  const place = new THREE.Object3D();
  panels.forEach((corners, i) => {
    const [a, b, c] = corners;
    const w = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const d = Math.hypot(c[0] - b[0], c[1] - b[1]);
    place.position.set((a[0] + c[0]) / 2, height + 0.3, -(a[1] + c[1]) / 2);
    place.rotation.y = Math.atan2(b[1] - a[1], b[0] - a[0]);
    place.scale.set(w, 0.06, d);
    place.updateMatrix();
    frame.setMatrixAt(i, place.matrix);
    place.position.y += 0.03;
    place.scale.set(w - 0.12, 0.06, d - 0.12);
    place.updateMatrix();
    glass.setMatrixAt(i, place.matrix);
  });
  [frame, glass].forEach((mesh) => {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
  });
}

/** Doors, windows, water tank and a tree for the example house. Never added to a measured roof. */
function furnish(scene) {
  const shutter = paint(COLOURS.shutter);
  const trim = paint(COLOURS.trim);
  box(scene, trim, [10.3, 0.22, 9.3], [0, 3.2, 0]);
  for (const y of [1.7, 4.8]) {
    for (const x of y < 3 ? [-3, 3.2] : [-3, 0.1, 3.2]) {
      box(scene, trim, [1.9, 1.75, 0.12], [x, y, -4.52]);
      box(scene, shutter, [1.5, 1.35, 0.2], [x, y, -4.54]);
    }
    for (const z of [-2.2, 1.8]) {
      box(scene, trim, [0.12, 1.75, 1.9], [5.02, y, z]);
      box(scene, shutter, [0.2, 1.35, 1.5], [5.04, y, z]);
    }
  }
  box(scene, trim, [1.8, 2.5, 0.12], [0.1, 1.25, -4.52]);
  box(scene, paint(COLOURS.door), [1.35, 2.2, 0.2], [0.1, 1.1, -4.55]);
  box(scene, trim, [2.6, 0.18, 1.3], [0.1, 2.75, -5]);

  // Stair room with the water tank on top
  box(scene, paint(COLOURS.room), [2.8, 2.3, 3.4], [-3.3, 7.45, 2.4]);
  box(scene, trim, [3.1, 0.18, 3.7], [-3.3, 8.68, 2.4]);
  const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.85, 1.5, 28), paint(COLOURS.tank));
  tank.position.set(-3.3, 9.5, 2.4);
  tank.castShadow = true;
  scene.add(tank);

  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.24, 3.4, 10), paint(COLOURS.trunk));
  trunk.position.set(7.3, 1.7, -2.6);
  trunk.castShadow = true;
  scene.add(trunk);
  const leaf = paint(COLOURS.leaf);
  for (const [r, x, y, z] of [[1.5, 7.3, 4.2, -2.6], [1.1, 8.2, 3.6, -2.2], [1.05, 6.7, 3.7, -3.4], [0.95, 7.6, 5.3, -2.9]]) {
    const crown = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 20), leaf);
    crown.position.set(x, y, z);
    crown.castShadow = true;
    crown.receiveShadow = true;
    scene.add(crown);
  }
}

/**
 * A building lit by the real position of the sun, seen looking towards the equator.
 * `outline` and `panels` are in metres as [east, north] around the middle of the roof.
 */
export default function RoofScene({ outline, panels, height, lat, hour, furnished = false, label }) {
  const boxRef = useRef(null);
  const draw = useRef(() => {});
  const now = useRef(hour);
  now.current = hour;

  useEffect(() => {
    const host = boxRef.current;
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      return undefined; // no WebGL: the sky and the sun still work
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    host.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const reach = furnished ? 8.8 : Math.max(...outline.map(([x, n]) => Math.hypot(x, n)), 4) + height * 0.35;
    const ground = new THREE.Mesh(new THREE.CylinderGeometry(reach * 1.12, reach * 1.12, 0.4, 72), paint(COLOURS.ground));
    ground.position.y = -0.2;
    ground.receiveShadow = true;
    scene.add(ground);
    building(scene, outline, height);
    solarPanels(scene, panels, height);
    if (furnished) furnish(scene);

    const ambient = new THREE.HemisphereLight(0xffffff, 0xf6cfd2, 1.9);
    const sun = new THREE.DirectionalLight(0xffffff, 2.6);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.normalBias = 0.04 + reach * 0.001;
    const span = reach * 1.5;
    Object.assign(sun.shadow.camera, { left: -span, right: span, top: span, bottom: -span, near: 0.1, far: reach * 8 });
    scene.add(ambient, sun, sun.target);

    const towardsPole = lat < 0 ? 1 : -1; // z of the viewer: north of the house, or south of it below the equator
    const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, reach * 20);
    camera.position.set(reach * 2.2, reach * 3, towardsPole * reach * 4);
    camera.lookAt(0, 0, 0);
    camera.position.y += height * 0.55;

    const warm = new THREE.Color(0xff9c5a);
    const white = new THREE.Color(0xfffaf0);
    draw.current = () => {
      const [e, u, n] = sunDirection(lat, now.current);
      sun.position.set(e, Math.max(u, 0.04), -n).multiplyScalar(reach * 4);
      sun.color.copy(warm).lerp(white, Math.min(1, u * 1.6));
      sun.intensity = 2.8 * Math.min(1, u * 3);
      ambient.intensity = 1.6 + 0.4 * Math.max(u, 0);
      renderer.render(scene, camera);
    };

    const fit = () => {
      const [w, h] = [host.clientWidth, host.clientHeight];
      if (!w || !h) return;
      renderer.setSize(w, h);
      const tall = Math.max(reach * 0.98, (reach * 1.14 * h) / w);
      Object.assign(camera, { top: tall, bottom: -tall, left: (-tall * w) / h, right: (tall * w) / h });
      camera.updateProjectionMatrix();
      draw.current();
    };
    fit();
    const resize = new ResizeObserver(fit);
    resize.observe(host);

    return () => {
      resize.disconnect();
      draw.current = () => {};
      scene.traverse((o) => {
        o.geometry?.dispose();
        [o.material].flat().forEach((m) => m?.dispose());
      });
      sun.shadow.map?.dispose();
      renderer.dispose();
      renderer.domElement.remove();
    };
  }, [outline, panels, height, lat, furnished]);

  useEffect(() => draw.current(), [hour]);

  return <div ref={boxRef} className="roof-scene" role="img" aria-label={label} />;
}
