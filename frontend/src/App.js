import React, { useState, useCallback } from 'react';
import './App.css';
import { ScannerHero } from './components/ScannerHero';
import { AuthenticityMeter } from './components/AuthenticityMeter';
import { WaveformVisualizer } from './components/WaveformVisualizer';
import { DataCard } from './components/DataCard';
import { ProjectHistory } from './components/ProjectHistory';
import { ForensicDetails } from './components/ForensicDetails';
import { Mic, Cpu, Activity, ShieldCheck, Fingerprint } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

function App() {
  const [analysisResult, setAnalysisResult] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleAnalysisComplete = useCallback((data) => {
    setAnalysisResult(data);
    setRefreshTrigger((prev) => prev + 1);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0B0F19] to-[#1A2035] text-white">
      {/* Navigation */}
      <header className="sticky top-0 z-50 glass-panel border-b border-white/5" data-testid="main-header">
        <div className="max-w-7xl mx-auto px-4 md:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3" data-testid="logo">
            <span className="font-black text-2xl italic tracking-tighter" style={{ fontFamily: 'Chivo, sans-serif' }}>
              <span className="text-[var(--cyan)] neon-glow">R</span>
              <span className="text-white">obot</span>
              {' '}
              <span className="text-[var(--cyan)] neon-glow">S</span>
              <span className="text-white">ongs</span>
            </span>
          </div>
          <div className="flex items-center gap-2">
            <Fingerprint className="w-4 h-4 text-[var(--fg-muted)]" />
            <span className="text-xs font-mono text-slate-400 hidden sm:inline">AI Forensic Analysis</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 md:px-8 py-8 md:py-12 space-y-8">
        {/* Hero Scanner */}
        <section data-testid="scanner-section">
          <ScannerHero
            onAnalysisComplete={handleAnalysisComplete}
            isAnalyzing={isAnalyzing}
            setIsAnalyzing={setIsAnalyzing}
          />
        </section>

        {/* Analysis Results */}
        <AnimatePresence mode="wait">
          {analysisResult && (
            <motion.div
              key="results"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.4 }}
            >
              {/* Summary bar */}
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
                className="glass-panel rounded-xl p-4 mb-6 flex flex-col sm:flex-row items-start sm:items-center gap-3"
                data-testid="analysis-summary"
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <p className="text-sm font-semibold text-white">{analysisResult.track_name}</p>
                    {analysisResult.dsp_analyzed && (
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[var(--success)]/10 text-[var(--success)] border border-[var(--success)]/20">
                        DSP Analyzed
                      </span>
                    )}
                    {!analysisResult.dsp_analyzed && (
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-500/10 text-slate-400 border border-slate-500/20">
                        AI Only
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed">{analysisResult.summary}</p>
                </div>
                <div className="font-mono text-xs text-slate-500">
                  ID: {analysisResult.id?.slice(0, 8)}
                </div>
              </motion.div>

              {/* Meter + Waveform + Cards Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                {/* Left column: Meter */}
                <div className="lg:col-span-4">
                  <AuthenticityMeter
                    score={analysisResult.authenticity_score}
                    verdict={analysisResult.verdict}
                  />
                </div>

                {/* Right column: Waveform + Cards */}
                <div className="lg:col-span-8 space-y-6">
                  <WaveformVisualizer
                    waveformData={analysisResult.waveform_data}
                    artifactSegments={analysisResult.artifact_segments}
                  />

                  {/* Data Breakdown Cards */}
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4" data-testid="data-cards-grid">
                    <DataCard
                      icon={Mic}
                      label="Vocal Purity"
                      value={analysisResult.vocal_purity}
                      description="AI vocal synthesis detection (RVC/So-VITS-SVC)"
                      delay={0.3}
                    />
                    <DataCard
                      icon={Cpu}
                      label="Instrumental Logic"
                      value={analysisResult.instrumental_logic}
                      description="MIDI patterns vs. human performance nuances"
                      delay={0.4}
                    />
                    <DataCard
                      icon={Activity}
                      label="Spectral Consistency"
                      value={analysisResult.spectral_consistency}
                      description="Digital noise from generative models"
                      delay={0.5}
                    />
                    <DataCard
                      icon={ShieldCheck}
                      label="Confidence Score"
                      value={analysisResult.confidence_score}
                      description="AI certainty in its own verdict"
                      delay={0.6}
                    />
                  </div>
                </div>
              </div>

              {/* Forensic DSP Details (only for file uploads) */}
              {analysisResult.forensic_detail && (
                <div className="mt-6">
                  <ForensicDetails forensicDetail={analysisResult.forensic_detail} />
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Project History */}
        <section data-testid="history-section">
          <ProjectHistory refreshTrigger={refreshTrigger} />
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-white/5 mt-12" data-testid="footer">
        <div className="max-w-7xl mx-auto px-4 md:px-8 py-6 flex flex-col sm:flex-row items-center justify-between gap-3">
          <span className="text-xs font-mono text-slate-500">
            Robot Songs v1.0 — AI Forensic Analysis Engine
          </span>
          <span className="text-xs font-mono text-slate-600">
            Powered by GPT-5.2
          </span>
        </div>
      </footer>
    </div>
  );
}

export default App;
