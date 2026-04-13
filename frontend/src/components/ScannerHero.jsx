import React, { useState, useRef, useCallback } from 'react';
import { UploadCloud, Link, Loader2, Music } from 'lucide-react';
import { motion } from 'framer-motion';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const ScannerHero = ({ onAnalysisComplete, isAnalyzing, setIsAnalyzing }) => {
  const [url, setUrl] = useState('');
  const [isDragActive, setIsDragActive] = useState(false);
  const [fileName, setFileName] = useState('');
  const fileInputRef = useRef(null);

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    setIsDragActive(true);
  }, []);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    setIsDragActive(false);
  }, []);

  const handleDrop = useCallback(async (e) => {
    e.preventDefault();
    setIsDragActive(false);
    const file = e.dataTransfer.files[0];
    if (file) await uploadFile(file);
  }, []);

  const handleFileSelect = async (e) => {
    const file = e.target.files[0];
    if (file) await uploadFile(file);
  };

  const uploadFile = async (file) => {
    setIsAnalyzing(true);
    setFileName(file.name);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const response = await fetch(`${API}/analyze/file`, {
        method: 'POST',
        body: formData,
      });
      const data = await response.json();
      onAnalysisComplete(data);
    } catch (err) {
      console.error('Upload error:', err);
    } finally {
      setIsAnalyzing(false);
      setFileName('');
    }
  };

  const handleUrlAnalyze = async () => {
    if (!url.trim()) return;
    setIsAnalyzing(true);
    try {
      const response = await fetch(`${API}/analyze/url`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: url.trim() }),
      });
      const data = await response.json();
      onAnalysisComplete(data);
      setUrl('');
    } catch (err) {
      console.error('URL analysis error:', err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleUrlAnalyze();
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, ease: 'easeOut' }}
      className="w-full"
      data-testid="scanner-hero"
    >
      {/* Drop Zone */}
      <div
        data-testid="drop-zone"
        className={`scanner-zone rounded-2xl p-8 md:p-12 cursor-pointer text-center ${isDragActive ? 'active' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => !isAnalyzing && fileInputRef.current?.click()}
      >
        {isAnalyzing && <div className="scan-line" />}
        
        <input
          ref={fileInputRef}
          type="file"
          accept="audio/*"
          onChange={handleFileSelect}
          className="hidden"
          data-testid="file-input"
        />

        <div className="flex flex-col items-center gap-4">
          {isAnalyzing ? (
            <>
              <Loader2 className="w-14 h-14 text-[var(--cyan)] animate-spin" />
              <p className="text-lg text-white font-semibold">
                Analyzing {fileName || 'track'}...
              </p>
              <p className="text-sm text-slate-400 font-mono">Running forensic scan</p>
            </>
          ) : (
            <>
              <UploadCloud className="w-14 h-14 text-[var(--cyan)] pulse-soft" />
              <p className="text-lg md:text-xl text-white font-semibold">
                Drag & Drop Audio File
              </p>
              <p className="text-sm text-slate-400">
                WAV, MP3, FLAC, OGG, AAC — or click to browse
              </p>
              <div className="flex items-center gap-2 mt-1">
                <Music className="w-4 h-4 text-slate-500" />
                <span className="text-xs text-slate-500 font-mono">Max file size: 50MB</span>
              </div>
            </>
          )}
        </div>
      </div>

      {/* OR divider */}
      <div className="flex items-center gap-4 my-6">
        <div className="flex-1 h-px bg-white/10" />
        <span className="text-xs font-mono tracking-[0.2em] text-slate-500 uppercase">or analyze via url</span>
        <div className="flex-1 h-px bg-white/10" />
      </div>

      {/* URL Input */}
      <div className="flex gap-3" data-testid="url-input-section">
        <div className="relative flex-1">
          <Link className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
          <input
            data-testid="url-input"
            type="text"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="https://youtube.com/watch?v=... or SoundCloud/Spotify URL"
            disabled={isAnalyzing}
            className="w-full bg-[#0B0F19]/80 border border-white/10 focus:border-[var(--cyan)] focus:ring-1 focus:ring-[var(--cyan)] text-white rounded-lg pl-11 pr-4 py-3 font-mono text-sm placeholder:text-slate-500 outline-none transition-all disabled:opacity-50"
          />
        </div>
        <button
          data-testid="analyze-url-btn"
          onClick={handleUrlAnalyze}
          disabled={isAnalyzing || !url.trim()}
          className="bg-[var(--cyan)] hover:bg-[var(--cyan-hover)] text-[#0B0F19] font-bold py-3 px-6 rounded-lg shadow-[0_0_15px_rgba(0,240,255,0.4)] hover:shadow-[0_0_25px_rgba(0,240,255,0.6)] transition-all duration-300 disabled:opacity-40 disabled:cursor-not-allowed whitespace-nowrap"
        >
          {isAnalyzing ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Analyze'}
        </button>
      </div>
    </motion.div>
  );
};

export default ScannerHero;
