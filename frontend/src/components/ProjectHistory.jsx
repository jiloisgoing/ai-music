import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Download, Clock, Music, RefreshCw } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const thumbnails = [
  'https://images.unsplash.com/photo-1633373513172-05e929f98e8b?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA2ODl8MHwxfHNlYXJjaHwzfHxlbGVjdHJvbmljJTIwbXVzaWMlMjBhbGJ1bSUyMGNvdmVyfGVufDB8fHx8MTc3NjEwMzgwN3ww&ixlib=rb-4.1.0&q=85&w=80&h=80',
  'https://images.unsplash.com/photo-1771795530885-2536b7c131d9?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA2ODl8MHwxfHNlYXJjaHw0fHxlbGVjdHJvbmljJTIwbXVzaWMlMjBhbGJ1bSUyMGNvdmVyfGVufDB8fHx8MTc3NjEwMzgwN3ww&ixlib=rb-4.1.0&q=85&w=80&h=80',
  'https://images.unsplash.com/photo-1703115015343-81b498a8c080?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA2ODl8MHwxfHNlYXJjaHwxfHxlbGVjdHJvbmljJTIwbXVzaWMlMjBhbGJ1bSUyMGNvdmVyfGVufDB8fHx8MTc3NjEwMzgwN3ww&ixlib=rb-4.1.0&q=85&w=80&h=80',
];

export const ProjectHistory = ({ refreshTrigger }) => {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API}/history`);
      const data = await res.json();
      setHistory(data);
    } catch (err) {
      console.error('Failed to fetch history:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, [refreshTrigger]);

  const downloadCertificate = async (scanId) => {
    try {
      const res = await fetch(`${API}/history/${scanId}/certificate`);
      const text = await res.text();
      const blob = new Blob([text], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `RS_Certificate_${scanId.slice(0, 8)}.txt`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Certificate download error:', err);
    }
  };

  const formatDate = (isoString) => {
    const d = new Date(isoString);
    return d.toLocaleDateString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric',
      hour: '2-digit', minute: '2-digit',
    });
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-[var(--success)]';
    if (score >= 50) return 'text-[var(--cyan)]';
    return 'text-[var(--danger)]';
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.6 }}
      className="glass-panel rounded-2xl p-6 md:p-8"
      data-testid="project-history"
    >
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <Clock className="w-4 h-4 text-[var(--fg-muted)]" />
          <p className="data-label">Scan History</p>
        </div>
        <button
          onClick={fetchHistory}
          className="text-slate-400 hover:text-[var(--cyan)] hover:bg-[var(--cyan)]/10 p-2 rounded-lg transition-all"
          data-testid="refresh-history-btn"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-12">
          <div className="w-6 h-6 border-2 border-[var(--cyan)] border-t-transparent rounded-full animate-spin" />
        </div>
      ) : history.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-12 text-slate-500">
          <Music className="w-10 h-10 mb-3 opacity-40" />
          <p className="text-sm font-mono">No scans yet</p>
          <p className="text-xs mt-1">Upload a track to get started</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full" data-testid="history-table">
            <thead>
              <tr className="border-b border-white/5">
                <th className="text-left py-3 px-2 data-label">Track</th>
                <th className="text-left py-3 px-2 data-label hidden md:table-cell">Date</th>
                <th className="text-left py-3 px-2 data-label">Score</th>
                <th className="text-left py-3 px-2 data-label">Verdict</th>
                <th className="text-right py-3 px-2 data-label">Action</th>
              </tr>
            </thead>
            <tbody>
              {history.map((scan, index) => (
                <tr
                  key={scan.id}
                  className="border-b border-white/5 hover:bg-white/[0.02] transition-colors"
                  data-testid={`history-row-${index}`}
                >
                  <td className="py-3 px-2">
                    <div className="flex items-center gap-3">
                      <img
                        src={thumbnails[index % thumbnails.length]}
                        alt=""
                        className="w-9 h-9 rounded-md object-cover opacity-80"
                      />
                      <span className="text-sm text-white truncate max-w-[200px]">
                        {scan.track_name}
                      </span>
                    </div>
                  </td>
                  <td className="py-3 px-2 hidden md:table-cell">
                    <span className="text-xs font-mono text-slate-400">
                      {formatDate(scan.timestamp)}
                    </span>
                  </td>
                  <td className="py-3 px-2">
                    <span className={`text-sm font-mono font-semibold ${getScoreColor(scan.authenticity_score)}`}>
                      {scan.authenticity_score}%
                    </span>
                  </td>
                  <td className="py-3 px-2">
                    <span className="text-xs font-mono text-slate-300">
                      {scan.verdict}
                    </span>
                  </td>
                  <td className="py-3 px-2 text-right">
                    <button
                      onClick={() => downloadCertificate(scan.id)}
                      className="text-slate-400 hover:text-[var(--cyan)] hover:bg-[var(--cyan)]/10 p-2 rounded-lg transition-all inline-flex items-center gap-1.5"
                      data-testid={`download-cert-btn-${index}`}
                    >
                      <Download className="w-3.5 h-3.5" />
                      <span className="text-xs font-mono hidden sm:inline">Certificate</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </motion.div>
  );
};

export default ProjectHistory;
