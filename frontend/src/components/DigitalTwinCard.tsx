import React from 'react';

interface DigitalTwinCardProps {
  twinResult: any;
}

export const DigitalTwinCard: React.FC<DigitalTwinCardProps> = ({ twinResult }) => {
  if (!twinResult) {
    return (
      <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
        <h3 style={{ fontSize: '1rem', color: 'var(--text-muted)' }}>Digital Twin Counterfactual Benchmark (Awaiting Trade...)</h3>
      </div>
    );
  }

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px', border: '1px solid var(--accent-cyan)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>
          Digital Twin Benchmark (EdgeKeeper vs Naive Baseline)
        </h3>
        <span className="badge badge-cyan">COUNTERFACTUAL BENCHMARK</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px', marginBottom: '16px' }}>
        <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '16px', borderRadius: '12px', textAlign: 'center' }}>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Edge Preserved ($)</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--accent-green)', marginTop: '4px' }} className="mono">
            ${twinResult.edge_preserved_dollars.toFixed(2)}
          </div>
        </div>

        <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '16px', borderRadius: '12px', textAlign: 'center' }}>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Execution Alpha (bps)</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--accent-cyan)', marginTop: '4px' }} className="mono">
            {twinResult.execution_alpha_bps.toFixed(0)} bps
          </div>
        </div>

        <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '16px', borderRadius: '12px', textAlign: 'center' }}>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Slippage Reduction %</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--accent-blue)', marginTop: '4px' }} className="mono">
            {twinResult.slippage_reduction_percent.toFixed(1)}%
          </div>
        </div>
      </div>

      <div style={{ background: 'rgba(0, 242, 254, 0.05)', padding: '14px', borderRadius: '10px', fontSize: '0.85rem', color: 'var(--text-primary)' }}>
        {twinResult.summary_verdict}
      </div>
    </div>
  );
};
