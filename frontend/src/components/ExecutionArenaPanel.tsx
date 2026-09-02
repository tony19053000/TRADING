import React from 'react';
import { NodeSimulation3D } from './NodeSimulation3D';

interface SpecialistData {
  type: string;
  name: string;
  description: string;
  icon: string;
  borderColor: string;
  textColor: string;
  winRate: number; // 0..100
  isActive: boolean;
}

interface ExecutionArenaPanelProps {
  activeTicker?: string;
  maxRisk?: number;
  selectedStrategy?: string;
  specialistWinRates?: Record<string, number>;
  simulationDistribution?: Record<string, number>;
  alpacaEquity?: number;
  alpacaBuyingPower?: number;
}

export const ExecutionArenaPanel: React.FC<ExecutionArenaPanelProps> = ({
  activeTicker = 'NVDA',
  maxRisk = 500,
  selectedStrategy = 'Adaptive',
  specialistWinRates = { Aggressive: 24, Patient: 45, Adaptive: 31, Alternative: 0 },
  simulationDistribution,
  alpacaEquity,
  alpacaBuyingPower
}) => {
  const activeStratUpper = (selectedStrategy || 'Adaptive').toUpperCase();

  const specialists: SpecialistData[] = [
    {
      type: 'AGGRESSIVE',
      name: 'Aggressive',
      description: 'Focus on immediate fills',
      icon: 'bolt',
      borderColor: 'border-l-red-500',
      textColor: 'text-red-500',
      winRate: specialistWinRates.Aggressive ?? specialistWinRates.aggressive ?? 24,
      isActive: activeStratUpper.includes('AGGRESSIVE')
    },
    {
      type: 'PATIENT',
      name: 'Patient',
      description: 'VWAP tracking logic',
      icon: 'hourglass_empty',
      borderColor: 'border-l-blue-400',
      textColor: 'text-blue-400',
      winRate: specialistWinRates.Patient ?? specialistWinRates.patient ?? 45,
      isActive: activeStratUpper.includes('PATIENT')
    },
    {
      type: 'ADAPTIVE',
      name: 'Adaptive',
      description: 'Dynamic spread capture',
      icon: 'tune',
      borderColor: 'border-l-green-400',
      textColor: 'text-green-400',
      winRate: specialistWinRates.Adaptive ?? specialistWinRates.adaptive ?? 31,
      isActive: activeStratUpper.includes('ADAPTIVE') || (!activeStratUpper.includes('AGGRESSIVE') && !activeStratUpper.includes('PATIENT') && !activeStratUpper.includes('ALTERNATIVE'))
    },
    {
      type: 'ALTERNATIVE',
      name: 'Alternative',
      description: 'Dark pool routing',
      icon: 'alt_route',
      borderColor: 'border-l-purple-400',
      textColor: 'text-purple-400',
      winRate: specialistWinRates.Alternative ?? specialistWinRates.alternative ?? 0,
      isActive: activeStratUpper.includes('ALTERNATIVE')
    }
  ];

  return (
    <aside className="w-[400px] h-screen fixed right-0 top-0 glass-panel border-l border-glass-border hidden lg:flex flex-col z-30 bg-surface/80">
      <div className="p-6 border-b border-glass-border flex justify-between items-center">
        <div>
          <h2 className="font-headline-lg text-lg font-semibold text-text-bright">Execution Arena</h2>
          <p className="font-metric-md text-xs text-primary-container flex items-center mt-1">
            <span className="w-1.5 h-1.5 rounded-full bg-primary-container mr-1.5 animate-pulse"></span> Live Simulation
          </p>
        </div>
        <button className="text-text-muted hover:text-text-bright">
          <span className="material-symbols-outlined">more_horiz</span>
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {/* 3D Simulation Viewport */}
        <div className="relative w-full h-48 rounded-xl overflow-hidden border border-glass-border bg-black">
          <NodeSimulation3D distribution={simulationDistribution} selectedStrategy={selectedStrategy} />
          <div className="absolute top-2 left-2 bg-black/50 backdrop-blur px-2 py-1 rounded text-[10px] font-metric-md text-text-bright border border-glass-border/50">
            1000 NODE SIM
          </div>
        </div>

        {/* Execution Specialists */}
        <div>
          <h3 className="font-label-caps text-label-caps text-text-muted tracking-widest mb-4">EXECUTION SPECIALISTS</h3>
          <div className="grid grid-cols-2 gap-3">
            {specialists.map((s) => (
              <div
                key={s.name}
                className={`glass-card p-3 border-l-2 ${s.borderColor} hover:bg-glass-surface transition-colors cursor-pointer ${
                  s.isActive ? 'bg-glass-surface' : s.winRate === 0 ? 'opacity-50' : ''
                }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <span className={`material-symbols-outlined ${s.textColor} text-sm`}>{s.icon}</span>
                  {s.isActive ? (
                    <span className="text-[10px] font-metric-md text-primary-container">ACTIVE</span>
                  ) : (
                    <span className="text-[10px] font-metric-md text-text-muted">{Math.round(s.winRate)}%</span>
                  )}
                </div>
                <p className="font-metric-md text-xs text-text-bright font-bold">{s.name}</p>
                <p className="text-[10px] font-body-sm text-text-muted mt-1 leading-tight">{s.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Current Context */}
        <div className="glass-card p-4">
          <h3 className="font-label-caps text-label-caps text-text-muted tracking-widest mb-3">CURRENT CONTEXT</h3>
          <div className="space-y-2">
            <div className="flex justify-between items-center text-sm">
              <span className="text-text-muted font-body-sm">Target Asset</span>
              <span className="font-metric-md text-text-bright font-bold">{activeTicker}</span>
            </div>
            <div className="flex justify-between items-center text-sm">
              <span className="text-text-muted font-body-sm">Max Risk</span>
              <span className="font-metric-md text-red-400">-${maxRisk.toFixed(2)}</span>
            </div>
            <div className="flex justify-between items-center text-sm">
              <span className="text-text-muted font-body-sm">Time Horizon</span>
              <span className="font-metric-md text-text-bright">Intraday</span>
            </div>
            {alpacaEquity !== undefined && (
              <div className="flex justify-between items-center text-sm pt-2 border-t border-glass-border">
                <span className="text-text-muted font-body-sm">Paper Account Equity</span>
                <span className="font-metric-md text-green-400">${alpacaEquity.toLocaleString('en-US', { minimumFractionDigits: 2 })}</span>
              </div>
            )}
            {alpacaBuyingPower !== undefined && (
              <div className="flex justify-between items-center text-sm">
                <span className="text-text-muted font-body-sm">Buying Power</span>
                <span className="font-metric-md text-text-bright">${alpacaBuyingPower.toLocaleString('en-US', { minimumFractionDigits: 2 })}</span>
              </div>
            )}
          </div>
        </div>
      </div>
    </aside>
  );
};
