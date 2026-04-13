import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  AlertTriangle, ChevronDown, ChevronUp, Waves, Wind,
  Radio, Disc, HeartPulse, BrainCircuit, Gauge, Volume2
} from 'lucide-react';

const SeverityBadge = ({ severity }) => {
  const colors = {
    high: 'bg-[var(--danger)]/15 text-[var(--danger)] border-[var(--danger)]/30',
    medium: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    low: 'bg-[var(--cyan)]/15 text-[var(--cyan)] border-[var(--cyan)]/30',
  };
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-[10px] font-mono uppercase tracking-wider border ${colors[severity] || colors.low}`}>
      {severity}
    </span>
  );
};

const MetricBar = ({ label, value, maxVal = 100, color = 'var(--cyan)', icon: Icon }) => {
  const pct = Math.min(100, Math.max(0, (value / maxVal) * 100));
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1.5">
          {Icon && <Icon className="w-3 h-3 text-slate-500" />}
          <span className="text-[10px] font-mono uppercase tracking-wider text-slate-400">{label}</span>
        </div>
        <span className="text-xs font-mono" style={{ color }}>{typeof value === 'number' ? value.toFixed(1) : value}</span>
      </div>
      <div className="h-1.5 rounded-full bg-white/5 overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 1, ease: 'easeOut' }}
          className="h-full rounded-full"
          style={{ backgroundColor: color }}
        />
      </div>
    </div>
  );
};

const ForensicSection = ({ title, icon: Icon, children, defaultOpen = false }) => {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="border border-white/5 rounded-xl overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-4 py-3 hover:bg-white/[0.02] transition-colors"
        data-testid={`forensic-section-${title.toLowerCase().replace(/\s+/g, '-')}`}
      >
        <div className="flex items-center gap-2">
          {Icon && <Icon className="w-4 h-4 text-[var(--cyan)]" />}
          <span className="text-sm font-semibold text-white">{title}</span>
        </div>
        {open ? <ChevronUp className="w-4 h-4 text-slate-500" /> : <ChevronDown className="w-4 h-4 text-slate-500" />}
      </button>
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <div className="px-4 pb-4 space-y-3">
              {children}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export const ForensicDetails = ({ forensicDetail }) => {
  if (!forensicDetail) return null;

  const {
    mfcc_analysis = {},
    jitter_shimmer = {},
    breath_detection = {},
    neural_haze = {},
    codec_analysis = {},
    prosody_drift = {},
    detection_triggers = [],
    forensic_confidence = {},
    duration_seconds = 0,
    has_vocals = false,
  } = forensicDetail;

  const fc = forensic_confidence;
  const componentScores = fc.component_scores || {};

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.3 }}
      className="space-y-4"
      data-testid="forensic-details"
    >
      {/* Header */}
      <div className="glass-panel rounded-2xl p-5 md:p-6">
        <div className="flex items-center gap-3 mb-4">
          <BrainCircuit className="w-5 h-5 text-[var(--cyan)]" />
          <h3 className="text-lg font-bold text-white" style={{ fontFamily: 'Chivo, sans-serif' }}>
            DSP Forensic Analysis
          </h3>
          <span className="ml-auto text-[10px] font-mono px-2 py-1 rounded bg-[var(--cyan)]/10 text-[var(--cyan)] border border-[var(--cyan)]/20">
            {duration_seconds}s / {has_vocals ? 'Vocals Detected' : 'Instrumental Only'}
          </span>
        </div>

        {/* Forensic Confidence Breakdown */}
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-4">
          <MetricBar label="MFCC Stability" value={componentScores.mfcc || 0} icon={Waves}
            color={componentScores.mfcc > 60 ? 'var(--success)' : componentScores.mfcc > 35 ? 'var(--cyan)' : 'var(--danger)'} />
          <MetricBar label="Bio Friction" value={componentScores.biological_friction || 0} icon={HeartPulse}
            color={componentScores.biological_friction > 60 ? 'var(--success)' : componentScores.biological_friction > 35 ? 'var(--cyan)' : 'var(--danger)'} />
          <MetricBar label="Breath Test" value={componentScores.breath || 0} icon={Wind}
            color={componentScores.breath > 60 ? 'var(--success)' : componentScores.breath > 35 ? 'var(--cyan)' : 'var(--danger)'} />
          <MetricBar label="Neural Haze" value={componentScores.neural_haze || 0} icon={Radio}
            color={componentScores.neural_haze > 60 ? 'var(--success)' : componentScores.neural_haze > 35 ? 'var(--cyan)' : 'var(--danger)'} />
          <MetricBar label="Codec Integrity" value={componentScores.codec_integrity || 0} icon={Disc}
            color={componentScores.codec_integrity > 60 ? 'var(--success)' : componentScores.codec_integrity > 35 ? 'var(--cyan)' : 'var(--danger)'} />
          <MetricBar label="Prosody" value={componentScores.prosody || 0} icon={Volume2}
            color={componentScores.prosody > 60 ? 'var(--success)' : componentScores.prosody > 35 ? 'var(--cyan)' : 'var(--danger)'} />
        </div>

        {/* Overall */}
        <div className="flex items-center gap-3 p-3 rounded-lg bg-white/[0.03] border border-white/5">
          <Gauge className="w-5 h-5 text-[var(--cyan)]" />
          <div className="flex-1">
            <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400">Overall Human-Likeness</div>
            <div className="text-xl font-mono font-semibold" style={{
              color: (fc.overall || 0) > 60 ? 'var(--success)' : (fc.overall || 0) > 35 ? 'var(--cyan)' : 'var(--danger)'
            }}>
              {(fc.overall || 0).toFixed(1)}%
            </div>
          </div>
        </div>
      </div>

      {/* Detection Triggers */}
      {detection_triggers.length > 0 && (
        <div className="glass-panel rounded-2xl p-5 md:p-6" data-testid="detection-triggers">
          <div className="flex items-center gap-2 mb-4">
            <AlertTriangle className="w-4 h-4 text-[var(--danger)]" />
            <h4 className="text-sm font-bold text-white">Detection Triggers ({detection_triggers.length})</h4>
          </div>
          <div className="space-y-2">
            {detection_triggers.map((t, i) => (
              <div key={i} className="flex items-start gap-3 p-3 rounded-lg bg-white/[0.02] border border-white/5" data-testid={`trigger-${i}`}>
                <SeverityBadge severity={t.severity} />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold text-white">{t.trigger}</p>
                  <p className="text-xs text-slate-400 mt-0.5 leading-relaxed">{t.detail}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Detailed Sections */}
      <div className="glass-panel rounded-2xl p-5 md:p-6 space-y-3" data-testid="forensic-sections">
        <ForensicSection title="MFCC Analysis" icon={Waves} defaultOpen={mfcc_analysis.is_suspiciously_stable}>
          <p className="text-xs text-slate-300 leading-relaxed">{mfcc_analysis.interpretation}</p>
          <div className="grid grid-cols-2 gap-3 mt-2">
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Mean Variance</div>
              <div className="text-sm font-mono text-white">{mfcc_analysis.mean_variance?.toFixed(4)}</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Delta Variance</div>
              <div className="text-sm font-mono text-white">{mfcc_analysis.delta_variance?.toFixed(4)}</div>
            </div>
          </div>
          {mfcc_analysis.stability_per_coefficient && (
            <div className="mt-2">
              <div className="text-[10px] font-mono text-slate-500 mb-1">Coefficient Stability (CV)</div>
              <div className="flex gap-1 h-12 items-end">
                {mfcc_analysis.stability_per_coefficient.map((cv, i) => (
                  <div key={i} className="flex-1 rounded-t-sm" style={{
                    height: `${Math.min(100, cv * 40)}%`,
                    backgroundColor: cv < 0.5 ? 'var(--danger)' : 'var(--cyan)',
                    opacity: 0.7,
                  }} title={`C${i}: ${cv}`} />
                ))}
              </div>
              <div className="flex gap-1 mt-0.5">
                {mfcc_analysis.stability_per_coefficient.map((_, i) => (
                  <div key={i} className="flex-1 text-center text-[8px] font-mono text-slate-600">C{i}</div>
                ))}
              </div>
            </div>
          )}
        </ForensicSection>

        <ForensicSection title="Biological Friction (Jitter & Shimmer)" icon={HeartPulse} defaultOpen={jitter_shimmer.jitter_flag || jitter_shimmer.shimmer_flag}>
          <p className="text-xs text-slate-300 leading-relaxed">{jitter_shimmer.interpretation}</p>
          {jitter_shimmer.vocal_detected ? (
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
              <div className="p-2 rounded bg-white/[0.03]">
                <div className="text-[10px] font-mono text-slate-500">Jitter</div>
                <div className={`text-sm font-mono ${jitter_shimmer.jitter_flag ? 'text-[var(--danger)]' : 'text-[var(--success)]'}`}>
                  {jitter_shimmer.jitter_percent?.toFixed(3)}%
                </div>
              </div>
              <div className="p-2 rounded bg-white/[0.03]">
                <div className="text-[10px] font-mono text-slate-500">Shimmer</div>
                <div className={`text-sm font-mono ${jitter_shimmer.shimmer_flag ? 'text-[var(--danger)]' : 'text-[var(--success)]'}`}>
                  {jitter_shimmer.shimmer_percent?.toFixed(3)}%
                </div>
              </div>
              <div className="p-2 rounded bg-white/[0.03]">
                <div className="text-[10px] font-mono text-slate-500">Mean Pitch</div>
                <div className="text-sm font-mono text-white">{jitter_shimmer.pitch_mean_hz?.toFixed(1)} Hz</div>
              </div>
              <div className="p-2 rounded bg-white/[0.03]">
                <div className="text-[10px] font-mono text-slate-500">Bio Score</div>
                <div className="text-sm font-mono text-[var(--cyan)]">{jitter_shimmer.biological_friction_score?.toFixed(1)}</div>
              </div>
            </div>
          ) : (
            <p className="text-xs text-slate-500 italic mt-1">Insufficient vocal content for analysis</p>
          )}
        </ForensicSection>

        <ForensicSection title="Breath & Silence Detection" icon={Wind} defaultOpen={breath_detection.generated_silence_suspected}>
          <p className="text-xs text-slate-300 leading-relaxed">{breath_detection.interpretation}</p>
          <div className="grid grid-cols-3 gap-2 mt-2">
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Gap Count</div>
              <div className="text-sm font-mono text-white">{breath_detection.gap_count}</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Noise Floor</div>
              <div className="text-sm font-mono text-white">{breath_detection.avg_gap_noise_floor_db?.toFixed(1)} dB</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Status</div>
              <div className={`text-sm font-mono ${breath_detection.generated_silence_suspected ? 'text-[var(--danger)]' : 'text-[var(--success)]'}`}>
                {breath_detection.generated_silence_suspected ? 'Synthetic' : breath_detection.natural_ambience_detected ? 'Natural' : 'Neutral'}
              </div>
            </div>
          </div>
        </ForensicSection>

        <ForensicSection title="Neural Haze (16k-22kHz)" icon={Radio} defaultOpen={neural_haze.neural_haze_detected}>
          <p className="text-xs text-slate-300 leading-relaxed">{neural_haze.interpretation}</p>
          <div className="grid grid-cols-3 gap-2 mt-2">
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">High-Band</div>
              <div className="text-sm font-mono text-white">{neural_haze.high_band_energy_db?.toFixed(1)} dB</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Mid-Band</div>
              <div className="text-sm font-mono text-white">{neural_haze.mid_band_energy_db?.toFixed(1)} dB</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Haze Score</div>
              <div className={`text-sm font-mono ${neural_haze.neural_haze_detected ? 'text-[var(--danger)]' : 'text-[var(--success)]'}`}>
                {neural_haze.haze_score?.toFixed(1)}
              </div>
            </div>
          </div>
          {neural_haze.flagged_regions?.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mt-2">
              {neural_haze.flagged_regions.map((r, i) => (
                <span key={i} className="text-[10px] font-mono px-2 py-0.5 rounded bg-[var(--danger)]/10 text-[var(--danger)] border border-[var(--danger)]/20">
                  {r.start}s - {r.end}s ({r.energy_db} dB)
                </span>
              ))}
            </div>
          )}
        </ForensicSection>

        <ForensicSection title="Lossy Codec Analysis" icon={Disc}>
          <p className="text-xs text-slate-300 leading-relaxed">{codec_analysis.interpretation}</p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Banding</div>
              <div className="text-sm font-mono text-white">{codec_analysis.banding_score?.toFixed(1)}%</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Hard Cutoff</div>
              <div className={`text-sm font-mono ${codec_analysis.has_hard_cutoff ? 'text-amber-400' : 'text-[var(--success)]'}`}>
                {codec_analysis.has_hard_cutoff ? 'Yes' : 'No'}
              </div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Null Count</div>
              <div className="text-sm font-mono text-white">{codec_analysis.spectral_null_count}</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Integrity</div>
              <div className="text-sm font-mono text-[var(--cyan)]">{codec_analysis.codec_integrity_score?.toFixed(1)}%</div>
            </div>
          </div>
        </ForensicSection>

        <ForensicSection title="Prosody & Emotional Drift" icon={Volume2}>
          <p className="text-xs text-slate-300 leading-relaxed">{prosody_drift.interpretation}</p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Pitch Variance</div>
              <div className="text-sm font-mono text-white">{prosody_drift.prosody_variance?.toFixed(4)}</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Pitch Range</div>
              <div className="text-sm font-mono text-white">{prosody_drift.pitch_range_hz?.toFixed(1)} Hz</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">BPM</div>
              <div className="text-sm font-mono text-white">{prosody_drift.estimated_bpm?.toFixed(1)}</div>
            </div>
            <div className="p-2 rounded bg-white/[0.03]">
              <div className="text-[10px] font-mono text-slate-500">Emotional Range</div>
              <div className={`text-sm font-mono ${(prosody_drift.emotional_range_score || 0) > 40 ? 'text-[var(--success)]' : 'text-[var(--danger)]'}`}>
                {prosody_drift.emotional_range_score?.toFixed(1)}
              </div>
            </div>
          </div>
        </ForensicSection>
      </div>
    </motion.div>
  );
};

export default ForensicDetails;
