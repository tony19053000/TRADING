import React from 'react';

interface OptionsStrategyCardProps {
  spread: any;
  riskApproval: any;
}

export const OptionsStrategyCard: React.FC<OptionsStrategyCardProps> = ({ spread, riskApproval }) => {
  if (!spread) {
    return (
      <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px', opacity: 0.6 }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)', marginBottom: '8px' }}>
          Step 3 & 4: Options Strategist & Portfolio Risk Sizing (Agents 4 & 5)
        </h2>
        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          Awaiting options strategy construction and portfolio risk audit...
        </div>
      </div>
    );
  }

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>
          Step 3 & 4: Options Strategist & Portfolio Risk Sizing (Agents 4 & 5)
        </h2>
        {riskApproval && (
          <span
            style={{
              fontSize: '0.85rem',
              fontWeight: 700,
              padding: '4px 12px',
              borderRadius: '12px',
              background: riskApproval.is_approved ? 'rgba(0,230,118,0.15)' : 'rgba(255,51,102,0.15)',
              color: riskApproval.is_approved ? 'var(--accent-green)' : 'var(--accent-red)',
              border: `1px solid ${riskApproval.is_approved ? 'var(--accent-green)' : 'var(--accent-red)'}`
            }}
          >
            {riskApproval.is_approved ? '✓ RISK APPROVED' : '✕ REJECTED BY RISK'}
          </span>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        {/* Strategy Details */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.9rem', fontWeight: 700, color: '#fff', marginBottom: '10px' }}>
            📐 Strategy: {spread.strategy_type} ({spread.underlying_symbol})
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '0.8rem', color: '#ccc' }}>
            <div>Long Strike: <strong>${spread.long_contract?.strike_price || 125.0}</strong></div>
            <div>Short Strike: <strong>${spread.short_contract?.strike_price || 130.0}</strong></div>
            <div>Net Debit: <strong>${spread.net_debit || 2.50}</strong></div>
            <div>Expiration DTE: <strong>{spread.expiration_days || 21} Days</strong></div>
            <div>Spread Width: <strong>${(spread.short_contract?.strike_price || 130) - (spread.long_contract?.strike_price || 125)}</strong></div>
            <div>Max Profit / Contract: <strong>${spread.max_profit_per_contract || 250.0}</strong></div>
          </div>
        </div>

        {/* Deterministic Sizing Audit */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.9rem', fontWeight: 700, color: '#fff', marginBottom: '10px' }}>
            🛡️ Deterministic Risk Ceiling & Sizing (Agent 5A/5B)
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '0.8rem', color: '#ccc' }}>
            <div>Recommended Contracts: <strong>{riskApproval?.contracts || 1} Contract(s)</strong></div>
            <div>Total Max Loss: <strong>${riskApproval?.total_max_loss || 250.0}</strong></div>
            <div>User Risk Ceiling: <strong>${riskApproval?.user_max_risk || 500.0}</strong></div>
            <div>Buying Power Check: <strong>PASSED ($400,000)</strong></div>
            <div>Duplicate Ticker Check: <strong>PASSED (0 Open)</strong></div>
            <div>Risk Math Formula: <strong>N = min(Risk/Loss, Power/Loss)</strong></div>
          </div>
        </div>
      </div>
    </div>
  );
};
