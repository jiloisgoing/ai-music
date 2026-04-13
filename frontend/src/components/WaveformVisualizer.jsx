import React from 'react';
import { motion } from 'framer-motion';

export const WaveformVisualizer = ({ waveformData = [], artifactSegments = [] }) => {
  const bars = waveformData.length > 0
    ? waveformData
    : Array.from({ length: 60 }, () => ({ value: 0.15, flagged: false }));

  const hasArtifacts = waveformData.some(b => b.flagged);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.4 }}
      className="glass-panel rounded-2xl p-6 md:p-8"
      data-testid="waveform-visualizer"
    >
      <div className="flex items-center justify-between mb-5">
        <p className="data-label">Waveform Analysis</p>
        {hasArtifacts && (
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-[var(--danger)] animate-pulse" />
            <span className="text-xs font-mono text-[var(--danger)]" data-testid="artifact-label">
              Artifact Detected
            </span>
          </div>
        )}
      </div>

      {/* Waveform bars */}
      <div className="flex items-end gap-[2px] h-32 md:h-40" data-testid="waveform-bars">
        {bars.map((bar, i) => (
          <motion.div
            key={i}
            initial={{ height: 0 }}
            animate={{ height: `${bar.value * 100}%` }}
            transition={{ duration: 0.5, delay: i * 0.01 }}
            className="flex-1 rounded-t-sm min-w-[2px]"
            style={{
              backgroundColor: bar.flagged ? 'var(--danger)' : 'var(--cyan)',
              opacity: bar.flagged ? 1 : 0.7,
              boxShadow: bar.flagged
                ? '0 0 6px var(--danger)'
                : 'none',
            }}
            data-testid={`waveform-bar-${i}`}
          />
        ))}
      </div>

      {/* Artifact segments legend */}
      {artifactSegments.length > 0 && (
        <div className="mt-4 flex flex-wrap gap-2">
          {artifactSegments.map((seg, i) => (
            <span
              key={i}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-[var(--danger)]/10 border border-[var(--danger)]/20 text-[var(--danger)] text-xs font-mono"
              data-testid={`artifact-segment-${i}`}
            >
              {seg}
            </span>
          ))}
        </div>
      )}
    </motion.div>
  );
};

export default WaveformVisualizer;
