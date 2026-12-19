import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { coords } from '../utils/format.js';

const RADIUS = 60;
const NEAR = 85;
const FAR = 250;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

function toPoint(lat, lng, radius) {
  const phi = ((90 - lat) * Math.PI) / 180;
  const theta = ((lng + 180) * Math.PI) / 180;
  return new THREE.Vector3(-radius * Math.sin(phi) * Math.cos(theta), radius * Math.cos(phi), radius * Math.sin(phi) * Math.sin(theta));
}

function toLatLng(point) {
  const p = point.clone().normalize();
  const lng = (Math.atan2(p.z, -p.x) * 180) / Math.PI - 180;
  return { lat: 90 - (Math.acos(clamp(p.y, -1, 1)) * 180) / Math.PI, lng: lng < -180 ? lng + 360 : lng };
}

export default function Globe({ start, onOpen, onClose }) {
  const boxRef = useRef(null);
  const controls = useRef({});
  const [target, setTarget] = useState(start);

  useEffect(() => {
    const box = boxRef.current;
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      onClose(); // no WebGL on this device
      return undefined;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    box.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 1000);
    camera.position.z = 190;
    scene.add(new THREE.AmbientLight(0xffffff, 1.6));
    const sun = new THREE.DirectionalLight(0xfff1d0, 2);
    sun.position.set(130, 60, 110);
    scene.add(sun);

    const globe = new THREE.Group();
    scene.add(globe);
    const texture = new THREE.TextureLoader().load('/textures/earth.jpg');
    texture.colorSpace = THREE.SRGBColorSpace;
    const earth = new THREE.Mesh(new THREE.SphereGeometry(RADIUS, 64, 64), new THREE.MeshLambertMaterial({ map: texture }));
    globe.add(earth);
    const pin = new THREE.Mesh(new THREE.SphereGeometry(1.1, 16, 16), new THREE.MeshBasicMaterial({ color: 0xf5b214 }));
    globe.add(pin);

    const place = ({ lat, lng }) => pin.position.copy(toPoint(lat, lng, RADIUS + 0.4));
    place(start);
    globe.rotation.x = (start.lat * Math.PI) / 180;
    globe.rotation.y = (-start.lng * Math.PI) / 180 - Math.PI / 2;

    const zoomBy = (d) => { camera.position.z = clamp(camera.position.z + d, NEAR, FAR); };
    controls.current = { zoomBy };

    const hit = (e) => {
      const r = renderer.domElement.getBoundingClientRect();
      const ray = new THREE.Raycaster();
      ray.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2), camera);
      const found = ray.intersectObject(earth)[0];
      return found && toLatLng(earth.worldToLocal(found.point.clone()));
    };

    let drag = null;
    const down = (e) => {
      drag = { x: e.clientX, y: e.clientY, moved: 0 };
      box.setPointerCapture(e.pointerId);
    };
    const move = (e) => {
      if (!drag) return;
      const dx = e.clientX - drag.x;
      const dy = e.clientY - drag.y;
      const speed = 0.004 * (camera.position.z / 190);
      globe.rotation.y += dx * speed;
      globe.rotation.x = clamp(globe.rotation.x + dy * speed, -1.4, 1.4);
      drag = { x: e.clientX, y: e.clientY, moved: drag.moved + Math.abs(dx) + Math.abs(dy) };
    };
    const up = (e) => {
      const at = drag && drag.moved < 5 && hit(e);
      drag = null;
      if (at) {
        place(at);
        setTarget(at);
      }
    };
    const cancel = () => { drag = null; };
    const wheel = (e) => {
      e.preventDefault();
      zoomBy(e.deltaY * 0.1);
    };
    const open = (e) => {
      const at = hit(e);
      if (at) onOpen(at);
    };
    box.addEventListener('pointerdown', down);
    box.addEventListener('pointermove', move);
    box.addEventListener('pointerup', up);
    box.addEventListener('pointercancel', cancel);
    box.addEventListener('wheel', wheel, { passive: false });
    box.addEventListener('dblclick', open);

    const fit = () => {
      renderer.setSize(box.clientWidth, box.clientHeight);
      camera.aspect = box.clientWidth / Math.max(box.clientHeight, 1);
      camera.updateProjectionMatrix();
    };
    fit();
    const resize = new ResizeObserver(fit);
    resize.observe(box);
    renderer.setAnimationLoop(() => renderer.render(scene, camera));

    return () => {
      resize.disconnect();
      renderer.setAnimationLoop(null);
      box.removeEventListener('pointerdown', down);
      box.removeEventListener('pointermove', move);
      box.removeEventListener('pointerup', up);
      box.removeEventListener('pointercancel', cancel);
      box.removeEventListener('wheel', wheel);
      box.removeEventListener('dblclick', open);
      earth.geometry.dispose();
      earth.material.dispose();
      texture.dispose();
      pin.geometry.dispose();
      pin.material.dispose();
      renderer.dispose();
      renderer.domElement.remove();
    };
  }, []);

  return (
    <div className="globe">
      <div ref={boxRef} className="globe-canvas" role="img" aria-label="Globe. Drag to turn it and click to choose a place." />
      <div className="map-tools">
        <button type="button" className="button" onClick={onClose}>Back to the map</button>
        <button type="button" className="button button-square" aria-label="Zoom in" onClick={() => controls.current.zoomBy?.(-25)}>+</button>
        <button type="button" className="button button-square" aria-label="Zoom out" onClick={() => controls.current.zoomBy?.(25)}>−</button>
      </div>
      <div className="map-actions">
        <button type="button" className="button button-primary" onClick={() => onOpen(target)}>
          Open {coords(target.lat, target.lng)}
        </button>
      </div>
    </div>
  );
}
