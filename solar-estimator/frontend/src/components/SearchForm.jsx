import React, { useState } from 'react';

export default function SearchForm({ onFind, finding, label }) {
  const [query, setQuery] = useState('');
  return (
    <form
      className="search"
      role="search"
      onSubmit={(e) => {
        e.preventDefault();
        if (query.trim()) onFind(query.trim());
      }}
    >
      <input
        type="search"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Address or coordinates"
        aria-label="Address, or latitude and longitude"
      />
      <button type="submit" className="button button-primary" disabled={finding}>{finding ? 'Finding…' : label}</button>
    </form>
  );
}
