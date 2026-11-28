import React from 'react';

interface LiveLogsCardProps {
  logs: any[];
}

export const LiveLogsCard: React.FC<LiveLogsCardProps> = ({ logs }) => {
  return (
    <div className="glass-panel" style={{ padding: '20px' }}>
      <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '16px', color: 'var(--text-secondary)' }}>
        Real-Time Multi-Agent Live Audit Stream (SSE Event Bus)
      </h3>

      <div style={{
        background: '#05070a',
        border: '1px solid var(--border-color)',
        borderRadius: '10px',
        padding: '16px',
        maxHeight: '240px',
        overflowY: 'auto',
        fontFamily: 'var(--font-mono)',
        fontSize: '0.8rem',
        display: 'flex',
        flexDirection: 'column',
        gap: '8px'
      }}>
        {logs && logs.length > 0 ? (
          logs.slice(-15).reverse().map((log, i) => (
            <div key={i} style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.05)', paddingBottom: '4px' }}>
              <span style={{ color: 'var(--text-muted)', marginRight: '8px' }}>[{log.timestamp.slice(11, 19)}]</span>
              <span style={{ color: 'var(--accent-cyan)', fontWeight: 700, marginRight: '8px' }}>[{log.agent_name}]</span>
              <span style={{ color: 'var(--text-primary)' }}>{log.message}</span>
            </div>
          ))
        ) : (
          <div style={{ color: 'var(--text-muted)' }}>Waiting for active agent events...</div>
        )}
      </div>
    </div>
  );
};
