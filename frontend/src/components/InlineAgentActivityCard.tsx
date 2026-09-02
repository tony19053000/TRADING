import React from 'react';

export interface WorkflowStateData {
  status?: string;
  active_ticker?: string;
  opportunity_candidate?: {
    ticker?: string;
    direction?: string;
    confidence_score?: number;
    evidence_summary?: string;
  };
  council_debate?: {
    bull_case?: string;
    bear_case?: string;
    synthesis_reasoning?: string;
    decision?: string;
    vote_split?: string; // e.g. "65% BULL / 35% BEAR"
  };
  options_strategy?: {
    strategy_type?: string;
    legs?: Array<{ action?: string; strike?: number; type?: string }>;
    net_debit?: number;
    max_profit?: number;
    max_loss?: number;
    contracts?: number;
  };
  risk_approval?: {
    approved?: boolean;
    contract_qty?: number;
    total_risk_exposure?: number;
    reason?: string;
  };
  selected_execution_plan?: {
    specialist_name?: string;
    limit_price?: number;
    execution_notes?: string;
  };
  alpaca_order?: {
    order_id?: string;
    status?: string;
    submitted_at?: string;
    legs?: any[];
  };
  guardian_status?: {
    action?: string;
    detail?: string;
  };
  digital_twin_result?: {
    edgekeeper_pnl?: number;
    naive_baseline_pnl?: number;
    outperformance?: number;
  };
  logs?: string[];
}

interface InlineAgentActivityCardProps {
  workflowState?: WorkflowStateData;
  isRunning?: boolean;
}

export const InlineAgentActivityCard: React.FC<InlineAgentActivityCardProps> = ({
  workflowState,
  isRunning = false
}) => {
  const status = (workflowState?.status || (isRunning ? 'RUNNING' : 'IDLE')).toUpperCase();

  // Council debate metrics
  let bullPct = 65;
  let bearPct = 35;
  if (workflowState?.council_debate?.vote_split) {
    const match = workflowState.council_debate.vote_split.match(/(\d+)%\s*BULL.*?(\d+)%\s*BEAR/i);
    if (match) {
      bullPct = parseInt(match[1], 10);
      bearPct = parseInt(match[2], 10);
    }
  }

  const isScoutDone = !!workflowState?.opportunity_candidate || status !== 'SCANNING';
  const isCouncilDone = !!workflowState?.council_debate || ['STRATEGIZING', 'SIMULATING', 'EXECUTING', 'GUARDIAN', 'COMPLETED'].includes(status);
  const isStrategistDone = !!workflowState?.options_strategy || ['SIMULATING', 'EXECUTING', 'GUARDIAN', 'COMPLETED'].includes(status);
  const isArenaDone = !!workflowState?.selected_execution_plan || ['EXECUTING', 'GUARDIAN', 'COMPLETED'].includes(status);
  const isOrderDone = !!workflowState?.alpaca_order || ['GUARDIAN', 'COMPLETED'].includes(status);

  return (
    <div className="glass-card p-5 max-w-xl border-l-4 border-l-primary-container">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          {isRunning ? (
            <span className="material-symbols-outlined text-primary-container text-sm animate-spin" style={{ fontVariationSettings: "'FILL' 1" }}>
              sync
            </span>
          ) : (
            <span className="material-symbols-outlined text-green-400 text-sm">check_circle</span>
          )}
          <h3 className="font-label-caps text-label-caps text-text-muted tracking-widest">AGENT ACTIVITY</h3>
        </div>
        <span
          className={`px-2 py-0.5 rounded text-[10px] font-metric-md border ${
            status === 'COMPLETED'
              ? 'bg-green-500/10 text-green-400 border-green-500/20'
              : status === 'REJECTED' || status === 'CANCELLED'
              ? 'bg-red-500/10 text-red-400 border-red-500/20'
              : 'bg-primary-container/10 text-primary-container border-primary-container/20'
          }`}
        >
          {status}
        </span>
      </div>

      <div className="space-y-3">
        {/* Market Intelligence */}
        <div className="flex items-start justify-between bg-black/20 p-3 rounded-lg border border-glass-border">
          <div>
            <p className="font-body-sm text-body-sm text-text-bright">Market Intelligence</p>
            <p className="font-metric-md text-[11px] text-text-muted mt-1">
              {workflowState?.opportunity_candidate
                ? `Scanned ${workflowState.opportunity_candidate.ticker} (${workflowState.opportunity_candidate.direction}, confidence ${Math.round(
                    (workflowState.opportunity_candidate.confidence_score || 0.85) * 100
                  )}%)`
                : 'Scanning order flow & sentiment'}
            </p>
          </div>
          {isScoutDone ? (
            <span className="material-symbols-outlined text-green-400 text-sm">check_circle</span>
          ) : (
            <span className="material-symbols-outlined text-primary-container text-sm animate-spin">sync</span>
          )}
        </div>

        {/* Opportunity Council */}
        <div className="flex items-start justify-between bg-black/20 p-3 rounded-lg border border-glass-border">
          <div className="w-full">
            <div className="flex justify-between items-center mb-2">
              <p className="font-body-sm text-body-sm text-text-bright">Opportunity Council</p>
              {isCouncilDone ? (
                <span className="material-symbols-outlined text-green-400 text-sm">check_circle</span>
              ) : status === 'DEBATING' ? (
                <span className="material-symbols-outlined text-primary-container text-sm animate-pulse">pending</span>
              ) : (
                <span className="material-symbols-outlined text-text-muted text-sm">schedule</span>
              )}
            </div>
            <div className="flex space-x-2 w-full h-1.5 rounded-full overflow-hidden bg-surface-container-high">
              <div className="bg-green-500 h-full" style={{ width: `${bullPct}%` }}></div>
              <div className="bg-red-500 h-full" style={{ width: `${bearPct}%` }}></div>
            </div>
            <div className="flex justify-between mt-1 text-[10px] font-metric-md">
              <span className="text-green-500">{bullPct}% BULL</span>
              <span className="text-red-500">{bearPct}% BEAR</span>
            </div>
          </div>
        </div>

        {/* Options Strategist & Risk */}
        {isStrategistDone && workflowState?.options_strategy && (
          <div className="flex items-start justify-between bg-black/20 p-3 rounded-lg border border-glass-border">
            <div>
              <p className="font-body-sm text-body-sm text-text-bright">Options Strategist & Risk Gate</p>
              <p className="font-metric-md text-[11px] text-primary-container mt-1">
                {workflowState.options_strategy.strategy_type || 'BULL_CALL_SPREAD'} (Net Debit: ${workflowState.options_strategy.net_debit?.toFixed(2) ?? '1.20'})
              </p>
              {workflowState.risk_approval && (
                <p className="font-metric-md text-[10px] text-green-400 mt-0.5">
                  Risk Gate Approved: {workflowState.risk_approval.contract_qty ?? 1} contract(s), Total Exp: ${workflowState.risk_approval.total_risk_exposure?.toFixed(2) ?? '120.00'}
                </p>
              )}
            </div>
            <span className="material-symbols-outlined text-green-400 text-sm">check_circle</span>
          </div>
        )}

        {/* Execution Arena */}
        {isArenaDone && workflowState?.selected_execution_plan && (
          <div className="flex items-start justify-between bg-black/20 p-3 rounded-lg border border-glass-border">
            <div>
              <p className="font-body-sm text-body-sm text-text-bright">Execution Arena Selection</p>
              <p className="font-metric-md text-[11px] text-text-muted mt-1">
                Selected <span className="text-green-400 font-bold">{workflowState.selected_execution_plan.specialist_name}</span> Strategy @ Limit ${workflowState.selected_execution_plan.limit_price?.toFixed(2) ?? '1.25'}
              </p>
            </div>
            <span className="material-symbols-outlined text-green-400 text-sm">check_circle</span>
          </div>
        )}

        {/* Alpaca Paper Order */}
        {isOrderDone && workflowState?.alpaca_order && (
          <div className="flex items-start justify-between bg-black/20 p-3 rounded-lg border border-glass-border">
            <div>
              <p className="font-body-sm text-body-sm text-text-bright">Alpaca Paper Order</p>
              <p className="font-metric-md text-[11px] text-green-400 mt-1">
                Submitted Order ID: {workflowState.alpaca_order.order_id?.slice(0, 8)}... ({workflowState.alpaca_order.status})
              </p>
            </div>
            <span className="material-symbols-outlined text-green-400 text-sm">check_circle</span>
          </div>
        )}

        {/* Guardian Watchdog */}
        {workflowState?.guardian_status && (
          <div className="flex items-start justify-between bg-black/20 p-3 rounded-lg border border-glass-border">
            <div>
              <p className="font-body-sm text-body-sm text-text-bright">Guardian Watchdog</p>
              <p className="font-metric-md text-[11px] text-text-muted mt-1">
                Action: <span className="text-primary-container">{workflowState.guardian_status.action}</span> - {workflowState.guardian_status.detail}
              </p>
            </div>
            <span className="material-symbols-outlined text-green-400 text-sm">shield</span>
          </div>
        )}
      </div>
    </div>
  );
};
