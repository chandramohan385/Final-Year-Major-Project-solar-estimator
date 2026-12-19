import React, { useState } from 'react';

export default function TopBar({ onFind, finding, onOpenHistory, onOpenUpload }) {
  const [query, setQuery] = useState('');
  const submit = (e) => {
    e.preventDefault();
    if (query.trim()) onFind(query.trim());
  };
  return (
    <header className="topbar">
      <h1 className="topbar-name">Solar Rooftop Estimator</h1>
      <form className="search" role="search" onSubmit={submit}>
        <input
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Address, or latitude, longitude"
          aria-label="Find a place"
        />
        <button type="submit" disabled={finding}>{finding ? 'Finding…' : 'Find'}</button>
      </form>
      <nav className="topbar-links" aria-label="Tools">
        <button type="button" onClick={onOpenHistory}>Past scans</button>
        <button type="button" onClick={onOpenUpload}>Use a photo</button>
        <a href="#method">How it works</a>
      </nav>
    </header>
  );
}
