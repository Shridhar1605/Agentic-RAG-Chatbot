import React, { useRef, useState, useCallback } from 'react';
import { uploadPdf } from '../services/chatApi';

interface Props {
  onUploadDone: (filename: string) => void;
}

type UploadStatus = 'idle' | 'uploading' | 'done' | 'error';

export function UploadPanel({ onUploadDone }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragOver, setDragOver] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [status, setStatus] = useState<UploadStatus>('idle');
  const [statusMsg, setStatusMsg] = useState('');
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([]);

  const handleFile = (file: File) => {
    if (!file.name.endsWith('.pdf')) {
      setStatus('error');
      setStatusMsg('Only PDF files are supported.');
      return;
    }
    setSelectedFile(file);
    setStatus('idle');
    setStatusMsg('');
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }, []);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  const handleUpload = async () => {
    if (!selectedFile || status === 'uploading') return;

    const result = await uploadPdf(selectedFile, (s, msg) => {
      setStatus(s === 'uploading' ? 'uploading' : s === 'done' ? 'done' : 'error');
      if (msg) setStatusMsg(msg);
    });

    if (result.success && result.filename) {
      setStatusMsg(`✓ ${result.filename} indexed`);
      setUploadedFiles((prev) => {
        if (prev.includes(result.filename!)) return prev;
        return [...prev, result.filename!];
      });
      onUploadDone(result.filename);
      setSelectedFile(null);
      if (inputRef.current) inputRef.current.value = '';
    } else {
      setStatusMsg(result.error ?? 'Upload failed');
    }
  };

  return (
    <div className="upload-panel">
      <span className="upload-label">Documents</span>

      {/* Drop zone */}
      <div
        className={`drop-zone${dragOver ? ' drag-over' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        role="button"
        tabIndex={0}
        aria-label="Upload PDF — click or drag and drop"
        onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
        id="pdf-drop-zone"
      >
        {/* Upload icon */}
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
          <polyline points="17 8 12 3 7 8" />
          <line x1="12" y1="3" x2="12" y2="15" />
        </svg>

        <p>
          {selectedFile
            ? <strong>{selectedFile.name}</strong>
            : <><strong>Click</strong> or drag &amp; drop</>}
        </p>
        {!selectedFile && <p style={{ fontSize: '11px', opacity: 0.6 }}>PDF only</p>}

        <input
          ref={inputRef}
          type="file"
          accept=".pdf"
          style={{ display: 'none' }}
          onChange={handleInputChange}
          id="pdf-file-input"
        />
      </div>

      {/* Upload button */}
      <button
        className="upload-btn"
        onClick={handleUpload}
        disabled={!selectedFile || status === 'uploading'}
        id="upload-submit-btn"
      >
        {status === 'uploading' ? (
          <><div className="spinner" /> Indexing…</>
        ) : (
          <>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="17 8 12 3 7 8" />
              <line x1="12" y1="3" x2="12" y2="15" />
              <path d="M5 20h14" />
            </svg>
            Upload &amp; Index
          </>
        )}
      </button>

      {/* Status message */}
      {statusMsg && (
        <div className={`upload-status ${status}`} role="status">
          {statusMsg}
        </div>
      )}

      {/* List of already-uploaded files */}
      {uploadedFiles.length > 0 && (
        <div className="uploaded-files">
          {uploadedFiles.map((f) => (
            <div className="uploaded-file-item" key={f}>
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                <polyline points="14 2 14 8 20 8" />
              </svg>
              {f}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
