import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

export const AuthenticityMeter = ({ score = 0, verdict = '' }) => {
  const [animatedScore, setAnimatedScore] = useState(0);
  const radius = 90;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (animatedScore / 100) * circumference;

  useEffect(() => {
    setAnimatedScore(0);
    const timer = setTimeout(() => setAnimatedScore(score), 100);
    return () => clearTimeout(timer);
  }, [score]);

  const getScoreColor = () => {
    if (animatedScore >= 80) return 'var(--success)';
    if (animatedScore >= 50) return 'var(--cyan)';
    return 'var(--danger)';
  };

  const getVerdictColor = () => {
    if (verdict.includes('Human')) return 'text-[var(--success)]';
    if (verdict.includes('AI')) return 'text-[var(--danger)]';
    return 'text-[var(--cyan)]';
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.5, delay: 0.2 }}
      className="glass-panel rounded-2xl p-6 md:p-8 flex flex-col items-center"
      data-testid="authenticity-meter"
    >
      <p className="data-label mb-6">Authenticity Score</p>

      <div className="relative w-[220px] h-[220px]">
        <svg className="w-full h-full -rotate-90" viewBox="0 0 200 200">
          {/* Background circle */}
          <circle
            cx="100"
            cy="100"
            r={radius}
            fill="none"
            stroke="rgba(255,255,255,0.06)"
            strokeWidth="12"
          />
          {/* Animated score arc */}
          <circle
            cx="100"
            cy="100"
            r={radius}
            fill="none"
            stroke={getScoreColor()}
            strokeWidth="12"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            style={{
              transition: 'stroke-dashoffset 2s ease-out, stroke 0.5s ease',
              filter: `drop-shadow(0 0 8px ${getScoreColor()})`,
            }}
          />
        </svg>

        {/* Center text */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span
            className="font-mono text-4xl md:text-5xl font-semibold"
            style={{ color: getScoreColor() }}
            data-testid="authenticity-score-value"
          >
            {animatedScore.toFixed(1)}%
          </span>
        </div>
      </div>

      <div className="mt-6 text-center">
        <p className={`font-mono text-sm font-semibold tracking-wider ${getVerdictColor()}`} data-testid="verdict-text">
          {verdict || '—'}
        </p>
      </div>
    </motion.div>
  );
};

export default AuthenticityMeter;
