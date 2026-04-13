import React from 'react';
import { motion } from 'framer-motion';

export const DataCard = ({ icon: Icon, label, value, description, delay = 0 }) => {
  const getValueColor = () => {
    const num = parseFloat(value);
    if (isNaN(num)) return 'text-[var(--cyan)]';
    if (num >= 80) return 'text-[var(--success)]';
    if (num >= 50) return 'text-[var(--cyan)]';
    return 'text-[var(--danger)]';
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay }}
      className="glass-panel glass-panel-hover rounded-xl p-5 md:p-6"
      data-testid={`data-card-${label.toLowerCase().replace(/\s+/g, '-')}`}
    >
      <div className="flex items-start justify-between mb-3">
        <p className="data-label">{label}</p>
        {Icon && <Icon className="w-4 h-4 text-[var(--fg-muted)]" />}
      </div>

      <p className={`font-mono text-2xl md:text-3xl font-medium ${getValueColor()}`}>
        {value}%
      </p>

      {description && (
        <p className="text-xs text-slate-400 mt-2 leading-relaxed">{description}</p>
      )}
    </motion.div>
  );
};

export default DataCard;
