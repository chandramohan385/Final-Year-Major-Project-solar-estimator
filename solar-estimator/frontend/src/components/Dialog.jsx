import React, { useEffect, useRef } from 'react';

/** Native modal dialog: the browser handles focus and the Escape key. */
export default function Dialog({ title, onClose, children }) {
  const ref = useRef(null);
  useEffect(() => {
    const dialog = ref.current;
    if (!dialog.open) dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog
      ref={ref}
      className="dialog"
      aria-labelledby="dialog-title"
      onCancel={(e) => {
        if (e.target !== ref.current) return; // closing the file picker also sends "cancel"
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => e.target === ref.current && onClose()}
    >
      <div className="dialog-body">
        <header className="dialog-head">
          <h2 id="dialog-title">{title}</h2>
          <button type="button" className="button" onClick={onClose}>Close</button>
        </header>
        {children}
      </div>
    </dialog>
  );
}
