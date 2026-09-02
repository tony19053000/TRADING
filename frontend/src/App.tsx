import React, { useState, useEffect, useRef } from 'react';
import { CanvasShader } from './components/CanvasShader';
import { SideNavBar } from './components/SideNavBar';
import { ExecutionArenaPanel } from './components/ExecutionArenaPanel';
import { InlineAgentActivityCard, type WorkflowStateData } from './components/InlineAgentActivityCard';

interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  isActivity?: boolean;
  timestamp: string;
}

export function App() {
  const [activeWatchlist, setActiveWatchlist] = useState<string[]>(['NVDA', 'AAPL', 'MSFT', 'SPY']);
  const [maxRisk, setMaxRisk] = useState<number>(500);
  const [inputPrompt, setInputPrompt] = useState<string>('');
  const [isEditingMaxRisk, setIsEditingMaxRisk] = useState<boolean>(false);
  const [tempMaxRisk, setTempMaxRisk] = useState<string>('500');

  // Backend state
  const [workflowState, setWorkflowState] = useState<WorkflowStateData>({
    status: 'IDLE',
    active_ticker: 'NVDA'
  });
  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [alpacaAccount, setAlpacaAccount] = useState<{ equity?: number; buying_power?: number }>({});
  const [arenaWinRates, setArenaWinRates] = useState<Record<string, number>>({
    Aggressive: 24,
    Patient: 45,
    Adaptive: 31,
    Alternative: 0
  });
  const [simulationDistribution, setSimulationDistribution] = useState<Record<string, number>>({
    aggressive: 240,
    patient: 450,
    adaptive: 310,
    alternative: 0
  });

  // Navigation & History Drawer state
  const [activeNav, setActiveNav] = useState<string>('history');
  const [showHistoryModal, setShowHistoryModal] = useState<boolean>(false);
  const [historyLogs, setHistoryLogs] = useState<any[]>([]);

  // Chat message history
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'welcome-1',
      sender: 'assistant',
      text: 'Welcome. Ready to monitor. Which assets should we track?',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    },
    {
      id: 'user-1',
      sender: 'user',
      text: 'Start Autopilot. Max loss $500.',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    },
    {
      id: 'assistant-2',
      sender: 'assistant',
      text: 'Autopilot engaged. Analyzing NVDA...',
      isActivity: true,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);

  const chatFeedRef = useRef<HTMLDivElement | null>(null);

  // Auto-scroll chat feed
  useEffect(() => {
    if (chatFeedRef.current) {
      chatFeedRef.current.scrollTop = chatFeedRef.current.scrollHeight;
    }
  }, [messages, workflowState]);

  // Poll workflow status every 1.5 seconds
  useEffect(() => {
    let isMounted = true;
    const fetchStatus = async () => {
      try {
        const res = await fetch('/api/workflow/status');
        if (res.ok) {
          const data = await res.json();
          if (isMounted && data) {
            setWorkflowState(data);
            const statusUpper = (data.status || 'IDLE').toUpperCase();
            setIsRunning(['SCANNING', 'DEBATING', 'STRATEGIZING', 'SIMULATING', 'EXECUTING', 'GUARDIAN'].includes(statusUpper));

            // Extract win rates and distributions if present
            if (data.simulation_results?.winning_strategy_distribution) {
              const dist = data.simulation_results.winning_strategy_distribution;
              setSimulationDistribution(dist);
              const total = Object.values(dist).reduce((a: number, b: any) => a + (Number(b) || 0), 0) || 1000;
              setArenaWinRates({
                Aggressive: Math.round(((dist.aggressive || 0) / total) * 100),
                Patient: Math.round(((dist.patient || 0) / total) * 100),
                Adaptive: Math.round(((dist.adaptive || 0) / total) * 100),
                Alternative: Math.round(((dist.alternative || 0) / total) * 100)
              });
            }
          }
        }
      } catch (err) {
        // Fallback for standalone/dev
      }
    };

    fetchStatus();
    const interval = setInterval(fetchStatus, 1500);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  // Fetch Alpaca System Config/Status
  useEffect(() => {
    const fetchAlpacaStatus = async () => {
      try {
        const res = await fetch('/api/system/status');
        if (res.ok) {
          const data = await res.json();
          if (data.alpaca_account) {
            setAlpacaAccount({
              equity: parseFloat(data.alpaca_account.equity || '100000'),
              buying_power: parseFloat(data.alpaca_account.buying_power || '400000')
            });
          }
        }
      } catch (err) {
        // Ignore fallback
      }
    };
    fetchAlpacaStatus();
  }, []);

  // Connect to SSE stream
  useEffect(() => {
    let eventSource: EventSource | null = null;
    try {
      eventSource = new EventSource('/api/events/stream');
      eventSource.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.message) {
            setHistoryLogs((prev) => [data.message, ...prev.slice(0, 49)]);
          }
        } catch (e) {
          // Ignore non-json
        }
      };
    } catch (e) {
      // SSE fallback
    }

    return () => {
      if (eventSource) eventSource.close();
    };
  }, []);

  // Start Autopilot Handler
  const handleStartAutopilot = async (customWatchlist?: string[], customRisk?: number) => {
    const targetWatchlist = customWatchlist || activeWatchlist;
    const targetRisk = customRisk || maxRisk;

    try {
      const res = await fetch('/api/workflow/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          max_risk: targetRisk,
          watchlist: targetWatchlist
        })
      });
      if (res.ok) {
        const data = await res.json();
        setIsRunning(true);
        if (data.state) setWorkflowState(data.state);
      }
    } catch (err) {
      console.error('Failed to start workflow:', err);
    }
  };

  // Stop Autopilot Handler
  const handleStopAutopilot = async () => {
    try {
      const res = await fetch('/api/workflow/stop', { method: 'POST' });
      if (res.ok) {
        setIsRunning(false);
      }
    } catch (err) {
      console.error('Failed to stop workflow:', err);
    }
  };

  // Toggle Watchlist Ticker Chip
  const toggleTicker = (ticker: string) => {
    let updated: string[];
    if (activeWatchlist.includes(ticker)) {
      if (activeWatchlist.length === 1) return; // Keep at least one
      updated = activeWatchlist.filter((t) => t !== ticker);
    } else {
      updated = [...activeWatchlist, ticker];
    }
    setActiveWatchlist(updated);
  };

  // Handle User Command Submit
  const handleSendMessage = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!inputPrompt.trim()) return;

    const userText = inputPrompt.trim();
    setInputPrompt('');

    const newMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: userText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, newMsg]);

    // Check if prompt contains custom risk or start command
    const riskMatch = userText.match(/max\s*loss\s*\$?(\d+)/i) || userText.match(/risk\s*\$?(\d+)/i);
    let parsedRisk = maxRisk;
    if (riskMatch) {
      parsedRisk = parseFloat(riskMatch[1]);
      setMaxRisk(parsedRisk);
    }

    // Add assistant acknowledgment
    setTimeout(() => {
      const assistantAck: ChatMessage = {
        id: `assistant-${Date.now()}`,
        sender: 'assistant',
        text: `Executing instruction: "${userText}". Monitoring ${activeWatchlist.join(', ')} with max risk $${parsedRisk}...`,
        isActivity: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages((prev) => [...prev, assistantAck]);
      handleStartAutopilot(activeWatchlist, parsedRisk);
    }, 400);
  };

  // Reset Session / New Chat
  const handleNewChat = async () => {
    await handleStopAutopilot();
    setMessages([
      {
        id: `welcome-${Date.now()}`,
        sender: 'assistant',
        text: 'Welcome. Ready to monitor. Which assets should we track?',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }
    ]);
    setWorkflowState({ status: 'IDLE', active_ticker: activeWatchlist[0] || 'NVDA' });
  };

  // Save Max Risk edit
  const handleSaveMaxRisk = () => {
    const val = parseFloat(tempMaxRisk);
    if (!isNaN(val) && val > 0) {
      setMaxRisk(val);
    }
    setIsEditingMaxRisk(false);
  };

  return (
    <div className="h-screen w-screen overflow-hidden flex font-body-md text-body-md relative bg-[#0A0D14] text-white">
      {/* Ambient WebGL Shader Background */}
      <CanvasShader />

      {/* Main Container */}
      <div className="relative z-10 flex w-full h-full">
        {/* Left Sidebar (SideNavBar) */}
        <SideNavBar
          onNewChat={handleNewChat}
          onOpenHistory={() => setShowHistoryModal(true)}
          activeNav={activeNav}
          setActiveNav={setActiveNav}
        />

        {/* Center Workspace */}
        <main className="flex-1 flex flex-col h-full ml-0 md:ml-64 mr-0 lg:mr-[400px] relative">
          {/* Mobile Header */}
          <header className="md:hidden flex justify-between items-center w-full px-6 py-4 sticky top-0 z-40 bg-surface-container-lowest/80 backdrop-blur-md border-b border-glass-border">
            <h1 className="font-headline-lg-mobile text-headline-lg-mobile font-bold text-primary">EdgeKeeper</h1>
            <button className="text-text-bright">
              <span className="material-symbols-outlined">menu</span>
            </button>
          </header>

          {/* Chat Feed */}
          <div ref={chatFeedRef} className="flex-1 overflow-y-auto p-6 md:p-10 lg:px-20 scroll-smooth pb-40">
            <div className="max-w-4xl mx-auto space-y-8">
              {messages.map((msg) => {
                if (msg.sender === 'assistant') {
                  return (
                    <div key={msg.id} className="flex space-x-4">
                      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary-container/20 border border-primary-container flex items-center justify-center mt-1">
                        <span className="material-symbols-outlined text-primary-container text-sm">robot_2</span>
                      </div>
                      <div className="flex-1 space-y-4">
                        <div className="glass-card p-4 inline-block max-w-2xl">
                          <p className="font-body-md text-body-md text-text-bright">{msg.text}</p>
                        </div>
                        {msg.isActivity && (
                          <InlineAgentActivityCard workflowState={workflowState} isRunning={isRunning} />
                        )}
                      </div>
                    </div>
                  );
                }

                // User Message
                return (
                  <div key={msg.id} className="flex space-x-4 justify-end">
                    <div className="flex-1 flex justify-end">
                      <div className="bg-surface-container-high p-4 rounded-2xl rounded-tr-sm inline-block max-w-2xl">
                        <p className="font-body-md text-body-md text-text-bright">{msg.text}</p>
                      </div>
                    </div>
                    <div className="flex-shrink-0 w-8 h-8 rounded-full bg-surface-bright flex items-center justify-center mt-1">
                      <span className="material-symbols-outlined text-text-bright text-sm">person</span>
                    </div>
                  </div>
                );
              })}

              {/* Ticker Selection Chips (Initial Choice) */}
              {messages.length <= 2 && (
                <div className="flex space-x-4 justify-end">
                  <div className="flex-1 flex justify-end">
                    <div className="flex flex-wrap gap-2 justify-end max-w-xl">
                      {['NVDA', 'AAPL', 'MSFT', 'SPY', 'QQQ', 'TSLA'].map((ticker) => {
                        const isSelected = activeWatchlist.includes(ticker);
                        return (
                          <button
                            key={ticker}
                            onClick={() => toggleTicker(ticker)}
                            className={`px-3 py-1.5 rounded-full border font-metric-md text-metric-md text-text-bright flex items-center transition-all cursor-pointer ${
                              isSelected
                                ? 'bg-surface-container-high border-primary-container/50 shadow-sm'
                                : 'bg-surface-container-low/50 border-glass-border opacity-60 hover:opacity-100'
                            }`}
                          >
                            <span className={`w-1.5 h-1.5 rounded-full mr-2 ${isSelected ? 'bg-primary-container' : 'bg-gray-500'}`}></span>
                            {ticker}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-surface-bright flex items-center justify-center mt-1 invisible">
                    <span className="material-symbols-outlined text-sm">person</span>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Bottom Input Area */}
          <div className="absolute bottom-0 left-0 right-0 p-6 md:p-8 bg-gradient-to-t from-background via-background/90 to-transparent">
            <div className="max-w-4xl mx-auto">
              {/* Structured Inputs (Docked Control Pills) */}
              <div className="flex space-x-2 mb-3 px-2 overflow-x-auto no-scrollbar">
                {isEditingMaxRisk ? (
                  <div className="flex items-center space-x-1 bg-surface-container-high/80 border border-primary-container rounded-md px-2 py-1">
                    <span className="font-metric-md text-xs text-text-muted">$</span>
                    <input
                      type="number"
                      value={tempMaxRisk}
                      onChange={(e) => setTempMaxRisk(e.target.value)}
                      onKeyDown={(e) => e.key === 'Enter' && handleSaveMaxRisk()}
                      className="w-16 bg-transparent text-xs font-metric-md text-white focus:outline-none"
                      autoFocus
                    />
                    <button onClick={handleSaveMaxRisk} className="text-xs text-primary-container font-bold px-1">
                      Save
                    </button>
                  </div>
                ) : (
                  <button
                    onClick={() => {
                      setTempMaxRisk(maxRisk.toString());
                      setIsEditingMaxRisk(true);
                    }}
                    className="px-3 py-1.5 rounded-md bg-surface-container-high/50 border border-glass-border font-metric-md text-xs text-text-muted flex items-center hover:bg-glass-surface transition-colors whitespace-nowrap cursor-pointer"
                  >
                    <span className="material-symbols-outlined text-[14px] mr-1">attach_money</span> Max Loss: ${maxRisk}
                  </button>
                )}

                <button className="px-3 py-1.5 rounded-md bg-surface-container-high/50 border border-glass-border font-metric-md text-xs text-text-muted flex items-center hover:bg-glass-surface transition-colors whitespace-nowrap">
                  <span className="material-symbols-outlined text-[14px] mr-1">account_balance_wallet</span> Capital: Auto
                </button>

                <button
                  onClick={() => {
                    if (isRunning) {
                      handleStopAutopilot();
                    } else {
                      handleStartAutopilot();
                    }
                  }}
                  className={`px-3 py-1.5 rounded-md border font-metric-md text-xs flex items-center transition-colors whitespace-nowrap cursor-pointer ${
                    isRunning
                      ? 'bg-primary-container/20 border-primary-container text-primary-container'
                      : 'bg-surface-container-high/50 border-glass-border text-text-muted hover:bg-glass-surface'
                  }`}
                >
                  <span className="material-symbols-outlined text-[14px] mr-1">tune</span>
                  Mode: {isRunning ? 'Autopilot (Running)' : 'Autopilot'}
                </button>
              </div>

              {/* Chat Input Box */}
              <form onSubmit={handleSendMessage} className="glass-card input-glow flex items-center p-2 relative bg-surface-container-low/50">
                <button type="button" className="p-2 text-text-muted hover:text-text-bright transition-colors rounded-lg">
                  <span className="material-symbols-outlined">add_circle</span>
                </button>
                <input
                  value={inputPrompt}
                  onChange={(e) => setInputPrompt(e.target.value)}
                  className="flex-1 bg-transparent border-none text-text-bright font-body-md focus:ring-0 placeholder:text-text-muted/50 px-2 outline-none"
                  placeholder="Command EdgeKeeper..."
                  type="text"
                />
                <button type="submit" className="p-2 bg-primary-container text-black rounded-lg hover:brightness-110 transition-all flex items-center justify-center cursor-pointer">
                  <span className="material-symbols-outlined text-sm" style={{ fontVariationSettings: "'FILL' 1" }}>
                    send
                  </span>
                </button>
              </form>
              <div className="text-center mt-2">
                <p className="font-metric-md text-[10px] text-text-muted/40">EdgeKeeper may hallucinate. Verify execution details.</p>
              </div>
            </div>
          </div>
        </main>

        {/* Right Sidebar (Execution Arena) */}
        <ExecutionArenaPanel
          activeTicker={workflowState.active_ticker || activeWatchlist[0] || 'NVDA'}
          maxRisk={maxRisk}
          selectedStrategy={workflowState.selected_execution_plan?.specialist_name || 'Adaptive'}
          specialistWinRates={arenaWinRates}
          simulationDistribution={simulationDistribution}
          alpacaEquity={alpacaAccount.equity}
          alpacaBuyingPower={alpacaAccount.buying_power}
        />
      </div>

      {/* History Drawer Modal */}
      {showHistoryModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm">
          <div className="glass-panel w-[500px] max-w-full p-6 rounded-xl border border-glass-border space-y-4">
            <div className="flex justify-between items-center border-b border-glass-border pb-3">
              <h3 className="font-headline-lg text-lg text-text-bright flex items-center">
                <span className="material-symbols-outlined mr-2 text-primary-container">history</span> Execution & Stream History
              </h3>
              <button onClick={() => setShowHistoryModal(false)} className="text-text-muted hover:text-white">
                <span className="material-symbols-outlined">close</span>
              </button>
            </div>
            <div className="max-h-80 overflow-y-auto space-y-2 font-metric-md text-xs">
              {historyLogs.length > 0 ? (
                historyLogs.map((log, idx) => (
                  <div key={idx} className="p-2.5 rounded bg-black/40 border border-glass-border/40 text-text-muted">
                    {log}
                  </div>
                ))
              ) : (
                <p className="text-text-muted text-center py-6">No historical activity logs recorded in this session yet.</p>
              )}
            </div>
            <div className="pt-2 text-right">
              <button
                onClick={() => setShowHistoryModal(false)}
                className="px-4 py-2 rounded-lg bg-surface-container-high text-white text-xs hover:bg-glass-surface"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
