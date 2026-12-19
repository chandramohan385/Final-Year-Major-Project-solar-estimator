import React, { useEffect, useRef, useState } from 'react';
import Dialog from './Dialog.jsx';
import { Ledger, moneyRows, roofRows } from './Ledger.jsx';

export default function UploadDialog({ onMeasure, onClose }) {
  const [photo, setPhoto] = useState(null); // { file, url }
  const [resolution, setResolution] = useState(0.25);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const [over, setOver] = useState(false);
  const inputRef = useRef(null);

  useEffect(() => () => { if (photo) URL.revokeObjectURL(photo.url); }, [photo]);

  const choose = (file) => {
    setOver(false);
    if (!file) return;
    setResult(null);
    if (!file.type.startsWith('image/')) {
      setError('That file is not an image. Choose a JPG, PNG or WebP photo.');
      return;
    }
    setError(null);
    setPhoto({ file, url: URL.createObjectURL(file) });
  };

  const measure = async () => {
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      setResult(await onMeasure(photo.file, resolution));
    } catch (err) {
      setError(err.message);
    }
    setBusy(false);
  };

  return (
    <Dialog title="Use a photo" onClose={onClose}>
      <p>Use a photo taken from straight above, by drone or satellite. Bright areas are counted as roof, so crop out roads and bare ground first.</p>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        hidden
        onChange={(e) => { choose(e.target.files[0]); e.target.value = ''; }}
      />
      {!photo && (
        <button
          type="button"
          className={`drop ${over ? 'is-over' : ''}`}
          onClick={() => inputRef.current.click()}
          onDragOver={(e) => { e.preventDefault(); setOver(true); }}
          onDragLeave={() => setOver(false)}
          onDrop={(e) => { e.preventDefault(); choose(e.dataTransfer.files[0]); }}
        >
          Choose a photo, or drop one here
        </button>
      )}
      {photo && (
        <>
          <div className="photo">
            <img src={photo.url} alt="The one you chose" />
            {result && <img className="photo-mask" src={result.mask_png_base64} alt="Area counted as roof" />}
          </div>
          <div className="photo-controls">
            <label className="field">
              <span>Ground covered by one pixel</span>
              <select value={resolution} disabled={busy} onChange={(e) => { setResolution(Number(e.target.value)); setResult(null); }}>
                <option value={0.1}>0.10 m (drone)</option>
                <option value={0.25}>0.25 m (aircraft)</option>
                <option value={0.5}>0.50 m (satellite)</option>
              </select>
            </label>
            <button type="button" className="button" disabled={busy} onClick={() => inputRef.current.click()}>Change photo</button>
            <button type="button" className="button button-primary" disabled={busy} onClick={measure}>{busy ? 'Measuring…' : 'Measure roof'}</button>
          </div>
        </>
      )}
      {error && <div className="message message-error" role="alert"><p>{error}</p></div>}
      {result && (
        <div className="photo-result">
          <Ledger title="Roof and panels" rows={roofRows(result)} />
          <Ledger title="Money" rows={moneyRows(result)} />
          <p className="note">A photo has no location, so this assumes Hyderabad's sunlight and the Indian prices you have set.</p>
        </div>
      )}
    </Dialog>
  );
}
