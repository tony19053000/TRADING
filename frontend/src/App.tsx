import { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { AutopilotCard } from './components/AutopilotCard';
import { CouncilDebateCard } from './components/CouncilDebateCard';
import { ArenaHeatmapCard } from './components/ArenaHeatmapCard';
import { DigitalTwinCard } from './components/DigitalTwinCard';
import { LiveLogsCard } from './components/LiveLogsCard';

export function App() {
  const [status, setStatus] = useState('IDLE');
  const [activeTicker, setActiveTicker] = useState<string | null>(null);
  const [maxRisk, setMaxRisk] = useState(500.0);
  const [watchlistStr, setWatchlistStr] = useState('NVDA, AAPL');
  const [alpacaStatus] = useState('CONNECTED');
  const [state, setState] = useState<any>({});

  // Fetch state status from backend API
  const fetchStatus = async () => {
    try {
      const res = await fetch('/api/workflow/status').catch(() => fetch('http://localhost:8000/api/workflow/status'));
      if (res && res.ok) {
        const data = await res.json();
        setState(data);
        setStatus(data.status || 'IDLE');
        setActiveTicker(data.active_ticker || null);
      }
    } catch (e) {
      console.error("Fetch status error:", e);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 1500);
    return () => clearInterval(interval);
  }, []);

  const handleStartAutopilot = async () => {
    try {
      const watchlist = watchlistStr
        .split(',')
        .map((s) => s.trim().toUpperCase())
        .filter((s) => s.length > 0);

      const payload = {
        watchlist: watchlist.length > 0 ? watchlist : ['NVDA', 'AAPL'],
        max_risk: maxRisk
      };

      let res = await fetch('/api/workflow/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      }).catch(() => null);

      if (!res || !res.ok) {
        res = await fetch('http://localhost:8000/api/workflow/start', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
      }

      fetchStatus();
    } catch (e) {
      console.error("Start autopilot error:", e);
    }
  };

  const handleStopAutopilot = async () => {
    try {
      await fetch('/api/workflow/stop', { method: 'POST' }).catch(() =>
        fetch('http://localhost:8000/api/workflow/stop', { method: 'POST' })
      );
      fetchStatus();
    } catch (e) {
      console.error("Stop autopilot error:", e);
    }
  };

  return (
    <div style={{ maxWidth: '1280px', margin: '0 auto', padding: '24px' }}>
      <Header
        status={status}
        activeTicker={activeTicker}
        alpacaStatus={alpacaStatus}
      />

      <AutopilotCard
        status={status}
        maxRisk={maxRisk}
        setMaxRisk={setMaxRisk}
        watchlistStr={watchlistStr}
        setWatchlistStr={setWatchlistStr}
        onStart={handleStartAutopilot}
        onStop={handleStopAutopilot}
      />

      <CouncilDebateCard debate={state.council_debate} />

      <ArenaHeatmapCard
        proposals={state.execution_proposals}
        simulationResults={state.simulation_results}
        winningPlan={state.selected_execution_plan}
      />

      <DigitalTwinCard twinResult={state.digital_twin_result} />

      <LiveLogsCard logs={state.logs || []} />
    </div>
  );
}

export default App;
