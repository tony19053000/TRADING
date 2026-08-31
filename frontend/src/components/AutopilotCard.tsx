import React from 'react';

interface AutopilotCardProps {
  status: string;
  maxRisk: number;
  setMaxRisk: (val: number) => void;
  watchlistStr: string;
  setWatchlistStr: (val: string) => void;
  onStart: () => void;
  onStop: () => void;
}

export const AutopilotCard: React.FC<AutopilotCardProps> = ({
  status,
  maxRisk,
  setMaxRisk,
  watchlistStr,
  setWatchlistStr,
  onStart,
  onStop
}) => {
  const isRunning = status !== 'IDLE' && status !== 'COMPLETED' && status !== 'REJECTED' && status !== 'CANCELLED';

  const defaultPresets = ['NVDA, AAPL', 'SPY, QQQ', 'MSFT, TSLA', 'NVDA, MSFT, AAPL'];

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <h2 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '16px', color: 'var(--accent-cyan)' }}>
        Autopilot Control Panel
      </h2>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr auto', gap: '20px', alignItems: 'flex-end' }}>
        <div>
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
          <label style={{ display: 'block', fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '6px' }}>
            Target Watchlist Tickers (comma separated)
          </label>
          <input
            type="text"
            value={watchlistStr}
            onChange={(e) => setWatchlistStr(e.target.value)}
            placeholder="e.g. NVDA, AAPL, MSFT"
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
          <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
            {defaultPresets.map((preset) => (
              <button
                key={preset}
                type="button"
                onClick={() => setWatchlistStr(preset)}
                style={{
                  background: 'rgba(255, 255, 255, 0.05)',
                  border: '1px solid var(--border-color)',
                  color: 'var(--text-secondary)',
                  padding: '3px 8px',
                  borderRadius: '4px',
                  fontSize: '0.75rem',
                  cursor: 'pointer'
                }}
              >
                {preset}
              </button>
            ))}
          </div>
        </div>

        <div>
          {!isRunning ? (
            <button className="btn-primary" onClick={onStart} style={{ padding: '12px 24px', fontSize: '0.95rem' }}>
              START AUTOPILOT
            </button>
          ) : (
            <button className="btn-danger" onClick={onStop} style={{ padding: '12px 24px', fontSize: '0.95rem' }}>
              STOP AUTOPILOT
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
