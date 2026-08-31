import React from 'react';

interface ArenaHeatmapCardProps {
  proposals: any[];
  simulationResults: any;
  winningPlan: any;
}

export const ArenaHeatmapCard: React.FC<ArenaHeatmapCardProps> = ({
  proposals,
  simulationResults,
  winningPlan
}) => {
  if (!proposals || proposals.length === 0) {
    return (
      <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
        <h3 style={{ fontSize: '1rem', color: 'var(--text-muted)' }}>Execution Arena (Awaiting Proposals...)</h3>
      </div>
    );
  }

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '16px', color: 'var(--accent-purple)' }}>
        Execution Arena (1,000 Futures Scenario Replay)
      </h3>

      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.85rem' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)' }}>
              <th style={{ padding: '10px' }}>Specialist</th>
              <th style={{ padding: '10px' }}>Strategy</th>
              <th style={{ padding: '10px' }}>Limit Price</th>
              <th style={{ padding: '10px' }}>Fill Rate %</th>
              <th style={{ padding: '10px' }}>Avg Friction</th>
              <th style={{ padding: '10px' }}>Robustness</th>
              <th style={{ padding: '10px' }}>Status</th>
            </tr>
          </thead>
          <tbody>
            {proposals.map((p, idx) => {
              const specType = p.specialist_type;
              const sim = simulationResults ? simulationResults[specType] : null;
              const isWinner = winningPlan && winningPlan.specialist_type === specType;

              return (
                <tr key={idx} style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.05)', background: isWinner ? 'rgba(0, 242, 254, 0.08)' : 'transparent' }}>
                  <td style={{ padding: '10px', fontWeight: 700 }}>{specType}</td>
                  <td style={{ padding: '10px' }}>{p.strategy_name}</td>
                  <td style={{ padding: '10px' }} className="mono">${p.initial_limit_price.toFixed(2)}</td>
                  <td style={{ padding: '10px' }} className="mono">{sim ? `${sim.fill_rate_percent}%` : 'N/A'}</td>
                  <td style={{ padding: '10px' }} className="mono">{sim ? `$${sim.avg_execution_friction.toFixed(2)}` : 'N/A'}</td>
                  <td style={{ padding: '10px' }} className="mono">{sim ? sim.robustness_score : 'N/A'}</td>
                  <td style={{ padding: '10px' }}>
                    {isWinner ? (
                      <span className="badge badge-green">WINNER</span>
                    ) : (
                      <span className="badge badge-amber">CONTENDER</span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
