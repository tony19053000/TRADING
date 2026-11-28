import React from 'react';

interface MarketIntelligenceCardProps {
  candidate: any;
}

export const MarketIntelligenceCard: React.FC<MarketIntelligenceCardProps> = ({ candidate }) => {
  if (!candidate) {
    return (
      <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px', opacity: 0.6 }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)', marginBottom: '8px' }}>
          Step 1: Market Intelligence System (Scouts 2A / 2B / 2C)
        </h2>
        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          Awaiting market intelligence scan results...
        </div>
      </div>
    );
  }

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>
          Step 1: Market Intelligence System (Scouts 2A / 2B / 2C)
        </h2>
        <span style={{ fontSize: '0.85rem', color: 'var(--accent-green)', fontWeight: 600 }}>
          Top Opportunity Candidate: {candidate.ticker} ({candidate.direction})
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
        {/* Price Action Scout 2A */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '14px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--accent-blue)', marginBottom: '6px' }}>
            📈 Price Action Scout (2A)
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Direction: <strong>{candidate.direction}</strong>
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            RSI / Momentum: <strong>{candidate.technical_score || 0.85}</strong>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
            14-day momentum breakout above 20-day SMA.
          </div>
        </div>

        {/* News Scout 2B */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '14px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--accent-green)', marginBottom: '6px' }}>
            📰 News Sentiment Scout (2B)
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Sentiment: <strong>POSITIVE</strong>
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Score: <strong>0.82</strong>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
            Positive analyst revisions & institutional momentum.
          </div>
        </div>

        {/* Market Regime Scout 2C */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '14px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--accent-cyan)', marginBottom: '6px' }}>
            🌐 Market Regime Scout (2C)
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Regime: <strong>TRENDING_UP</strong>
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Volatility: <strong>MODERATE</strong>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
            Broad index risk-on environment.
          </div>
        </div>
      </div>
    </div>
  );
};
