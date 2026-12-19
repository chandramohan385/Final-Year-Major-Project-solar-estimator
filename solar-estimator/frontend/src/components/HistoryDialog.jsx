import React from 'react';
import Dialog from './Dialog.jsx';
import { number } from '../utils/format.js';

const when = (iso) => new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(iso));

/** `scans` is undefined while loading and null when the server cannot be reached. */
export default function HistoryDialog({ scans, onOpen, onClose }) {
  return (
    <Dialog title="Past scans" onClose={onClose}>
      {scans === undefined && <p>Loading…</p>}
      {scans === null && <p>The server is not responding, so past scans cannot be shown. Check that the backend is running.</p>}
      {scans?.length === 0 && <p>No scans yet. Scan a roof and it will be kept here.</p>}
      {scans?.length > 0 && (
        <ul className="history">
          {scans.map((scan) => (
            <li key={scan.id}>
              <button type="button" onClick={() => onOpen(scan)}>
                <span className="history-place">{scan.address}</span>
                <span className="history-when">{when(scan.created_at)}</span>
                <span className="history-size">{number(scan.total_area_m2)} m² roof</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </Dialog>
  );
}
