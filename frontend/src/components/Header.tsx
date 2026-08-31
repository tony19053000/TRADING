import React from 'react';

interface HeaderProps {
  status: string;
  activeTicker: string | null;
  alpacaStatus: string;
}

export const Header: React.FC<HeaderProps> = ({ status, activeTicker, alpacaStatus }) => {
  return (
    <header className="glass-panel" style={{ padding: '16px 24px', marginBottom: '24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <h1 style={{ fontSize: '1.5rem', fontWeight: 800, background: 'linear-gradient(135deg, #00f2fe, #4facfe)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
          EDGEKEEPER
        </h1>
        <span className="badge badge-cyan">PAPER TRADING ONLY</span>
        <span className="badge badge-green">Gemini Free Tier</span>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
        <div>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Status: </span>
          <span className="badge badge-amber mono">{status}</span>
        </div>

        {activeTicker && (
          <div>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Active Ticker: </span>
            <span className="badge badge-cyan mono">{activeTicker}</span>
          </div>
        )}

        <div>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Alpaca Broker: </span>
          <span className="badge badge-green">{alpacaStatus}</span>
        </div>
      </div>
    </header>
  );
};
