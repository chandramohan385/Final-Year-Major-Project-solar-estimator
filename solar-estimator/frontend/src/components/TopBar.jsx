import React from 'react';

export default function TopBar({ onHome, onOpenHistory, onOpenUpload, children }) {
  return (
    <header className="topbar">
      <button type="button" className="topbar-name" onClick={onHome}>Solar Rooftop Estimator</button>
      {children}
      <nav className="topbar-links" aria-label="Tools">
        <button type="button" onClick={onOpenHistory}>Past scans</button>
        <button type="button" onClick={onOpenUpload}>Use a photo</button>
        <a href="#method">How it works</a>
      </nav>
    </header>
  );
}
