import React from 'react';

interface CouncilDebateCardProps {
  debate: any;
}

export const CouncilDebateCard: React.FC<CouncilDebateCardProps> = ({ debate }) => {
  if (!debate) {
    return (
      <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
        <h3 style={{ fontSize: '1rem', color: 'var(--text-muted)' }}>Opportunity Council Debate (Awaiting Candidates...)</h3>
      </div>
    );
  }

  return (
    <div className="glass-panel" style={{ padding: '20px', marginBottom: '24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent-blue)' }}>
          Opportunity Council Debate (Sub-Agents 3A / 3B / 3C)
        </h3>
        <span className={`badge ${debate.judge_decision === 'APPROVE' ? 'badge-green' : 'badge-red'}`}>
          JUDGE DECISION: {debate.judge_decision}
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '16px' }}>
        <div style={{ background: 'rgba(0, 230, 118, 0.05)', border: '1px solid rgba(0, 230, 118, 0.2)', padding: '16px', borderRadius: '12px' }}>
          <h4 style={{ color: 'var(--accent-green)', fontSize: '0.9rem', marginBottom: '8px' }}>Bull Advocate (3A)</h4>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{debate.bull_case}</p>
          <div style={{ marginTop: '8px', fontSize: '0.8rem', color: 'var(--accent-cyan)' }}>
            Confidence: {(debate.bull_confidence * 100).toFixed(0)}%
          </div>
        </div>

        <div style={{ background: 'rgba(255, 23, 68, 0.05)', border: '1px solid rgba(255, 23, 68, 0.2)', padding: '16px', borderRadius: '12px' }}>
          <h4 style={{ color: 'var(--accent-red)', fontSize: '0.9rem', marginBottom: '8px' }}>Bear Critic (3B)</h4>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>{debate.critic_case}</p>
          <div style={{ marginTop: '8px', fontSize: '0.8rem', color: 'var(--accent-amber)' }}>
            Risk Severity: {debate.critic_risk_level}
          </div>
        </div>
      </div>

      <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '14px', borderRadius: '10px' }}>
        <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--accent-cyan)', marginBottom: '4px' }}>
          Judge Rationale:
        </div>
        <div style={{ fontSize: '0.85rem', color: 'var(--text-primary)' }}>{debate.judge_reasoning}</div>
      </div>
    </div>
  );
};
