import React from 'react';

interface AutopilotCardProps {
  status: string;
  maxRisk: number;
  setMaxRisk: (val: number) => void;
  onStart: () => void;
  onStop: () => void;
}

export const AutopilotCard: React.FC<AutopilotCardProps> = ({
  status,
  maxRisk,
  setMaxRisk,
  onStart,
  onStop
}) => {
  const isRunning = status !== 'IDLE' && status !== 'COMPLETED' && status !== 'REJECTED' && status !== 'CANCELLED';

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <h2 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '16px', color: 'var(--accent-cyan)' }}>
        Autopilot Control
      </h2>

      <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
        <div style={{ flex: 1 }}>
          <label style={{ display: 'block', fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '6px' }}>
            Max Risk Capital Limit ($)
          </label>
          <input
            type="number"
            value={maxRisk}
            onChange={(e) => setMaxRisk(Number(e.target.value))}
            style={{
              width: '100%',
              background: 'rgba(0, 0, 0, 0.4)',
              border: '1px solid var(--border-color)',
              color: '#fff',
              padding: '10px 14px',
              borderRadius: '8px',
              fontFamily: 'var(--font-mono)'
            }}
          />
        </div>

        <div>
          {!isRunning ? (
            <button className="btn-primary" onClick={onStart}>
              START AUTOPILOT
            </button>
          ) : (
            <button className="btn-danger" onClick={onStop}>
              STOP AUTOPILOT
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
