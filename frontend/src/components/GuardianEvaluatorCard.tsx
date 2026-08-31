import React from 'react';

interface GuardianEvaluatorCardProps {
  guardianStatus: any;
  orderInfo: any;
}

export const GuardianEvaluatorCard: React.FC<GuardianEvaluatorCardProps> = ({ guardianStatus, orderInfo }) => {
  if (!orderInfo && !guardianStatus) {
    return (
      <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px', opacity: 0.6 }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)', marginBottom: '8px' }}>
          Step 6 & 7: Order Execution & Guardian Agent (Agents 6 & 7)
        </h2>
        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          Awaiting order placement and Guardian monitoring...
        </div>
      </div>
    );
  }

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)', marginBottom: '16px' }}>
        Step 6 & 7: Order Execution & Guardian Agent (Agents 6 & 7)
      </h2>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        {/* Alpaca Paper Order Info */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--accent-green)', marginBottom: '8px' }}>
            ⚡ Alpaca Paper REST Order Submission
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Order ID: <strong style={{ fontFamily: 'var(--font-mono)' }}>{orderInfo?.order_id || 'ALP-PAPER-LIVE'}</strong>
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Status: <strong style={{ color: 'var(--accent-green)' }}>{orderInfo?.status || 'ACCEPTED'} (PAPER ONLY)</strong>
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Submitted Limit Price: <strong>${orderInfo?.limit_price || 2.52}</strong>
          </div>
        </div>

        {/* Guardian Agent Monitor */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--accent-cyan)', marginBottom: '8px' }}>
            🛡️ Guardian Agent System (7A Order / 7B Thesis / 7C Position)
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            Action: <strong>{guardianStatus?.action || 'REPRICED'}</strong>
          </div>
          <div style={{ fontSize: '0.8rem', color: '#ccc', marginBottom: '4px' }}>
            New Limit Price: <strong>${guardianStatus?.new_limit_price || 2.54}</strong>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
            {guardianStatus?.reasoning || 'Order repriced cleanly within safe risk ceiling to capture liquidity.'}
          </div>
        </div>
      </div>
    </div>
  );
};
