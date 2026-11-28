import React from 'react';

interface PipelineStepsCardProps {
  status: string;
  activeTicker: string | null;
}

interface StepInfo {
  number: number;
  name: string;
  agents: string;
  keyState: string[];
}

export const PipelineStepsCard: React.FC<PipelineStepsCardProps> = ({ status, activeTicker }) => {
  const steps: StepInfo[] = [
    { number: 1, name: "Market Intelligence", agents: "Scouts 2A/2B/2C", keyState: ["SCANNING"] },
    { number: 2, name: "Opportunity Council", agents: "Debate 3A/3B/3C", keyState: ["DEBATING"] },
    { number: 3, name: "Options Strategist", agents: "Builder 4A/4B/4C", keyState: ["STRATEGIZING"] },
    { number: 4, name: "Portfolio & Risk", agents: "Allocators 5A/5B", keyState: ["PORTFOLIO_AUDIT"] },
    { number: 5, name: "Futures & Arena", agents: "1000 Sim & Arena Judge", keyState: ["FUTURES_SIMULATION", "EXECUTION_ARENA"] },
    { number: 6, name: "Alpaca Execution", agents: "Paper API Service", keyState: ["ORDER_EXECUTION"] },
    { number: 7, name: "Guardian System", agents: "Guardians 7A/7B/7C", keyState: ["GUARDIAN"] },
    { number: 8, name: "Digital Twin & Evaluator", agents: "Counterfactual & Memory", keyState: ["EVALUATOR", "COMPLETED"] },
  ];

  // Helper to determine step status: 'completed', 'active', or 'pending'
  const getStepState = (stepKeyStates: string[]): 'completed' | 'active' | 'pending' => {
    if (status === 'COMPLETED') return 'completed';
    if (status === 'IDLE') return 'pending';

    const order = [
      "SCANNING",
      "DEBATING",
      "STRATEGIZING",
      "PORTFOLIO_AUDIT",
      "FUTURES_SIMULATION",
      "EXECUTION_ARENA",
      "ORDER_EXECUTION",
      "GUARDIAN",
      "EVALUATOR",
      "COMPLETED"
    ];

    const currentIdx = order.indexOf(status);
    const stepFirstIdx = Math.min(...stepKeyStates.map(s => order.indexOf(s)).filter(i => i !== -1));

    if (currentIdx === stepFirstIdx || stepKeyStates.includes(status)) {
      return 'active';
    }
    if (currentIdx > stepFirstIdx) {
      return 'completed';
    }
    return 'pending';
  };

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>
          8-Step Autonomous Multi-Agent Pipeline
        </h2>
        {activeTicker && (
          <span style={{ fontSize: '0.85rem', color: '#fff', background: 'rgba(0,229,255,0.15)', padding: '4px 12px', borderRadius: '12px', border: '1px solid var(--accent-cyan)' }}>
            Active Symbol: <strong>{activeTicker}</strong>
          </span>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(8, 1fr)', gap: '8px' }}>
        {steps.map((step) => {
          const stepState = getStepState(step.keyState);
          let bg = 'rgba(255, 255, 255, 0.03)';
          let border = '1px solid rgba(255, 255, 255, 0.1)';
          let badgeBg = 'rgba(255, 255, 255, 0.1)';
          let badgeText = '#888';

          if (stepState === 'active') {
            bg = 'rgba(0, 229, 255, 0.12)';
            border = '1px solid var(--accent-cyan)';
            badgeBg = 'var(--accent-cyan)';
            badgeText = '#000';
          } else if (stepState === 'completed') {
            bg = 'rgba(0, 230, 118, 0.1)';
            border = '1px solid var(--accent-green)';
            badgeBg = 'var(--accent-green)';
            badgeText = '#000';
          }

          return (
            <div
              key={step.number}
              style={{
                background: bg,
                border: border,
                borderRadius: '8px',
                padding: '12px 8px',
                textAlign: 'center',
                transition: 'all 0.3s ease'
              }}
            >
              <div
                style={{
                  width: '24px',
                  height: '24px',
                  borderRadius: '50%',
                  background: badgeBg,
                  color: badgeText,
                  fontWeight: 700,
                  fontSize: '0.75rem',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 8px auto'
                }}
              >
                {stepState === 'completed' ? '✓' : step.number}
              </div>
              <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#fff', marginBottom: '4px', lineHeight: 1.2 }}>
                {step.name}
              </div>
              <div style={{ fontSize: '0.65rem', color: 'var(--text-secondary)' }}>
                {step.agents}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
