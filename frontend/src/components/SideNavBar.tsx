import React from 'react';

interface SideNavBarProps {
  onNewChat: () => void;
  onOpenHistory?: () => void;
  activeNav?: string;
  setActiveNav?: (nav: string) => void;
}

export const SideNavBar: React.FC<SideNavBarProps> = ({
  onNewChat,
  onOpenHistory,
  activeNav = 'history',
  setActiveNav
}) => {
  return (
    <nav className="bg-surface/50 dark:bg-surface/50 h-screen w-64 rounded-r-xl backdrop-blur-xl border-r border-glass-border fixed left-0 top-0 flex flex-col p-6 z-20 hidden md:flex">
      <div className="flex items-center space-x-3 mb-8">
        <div className="w-8 h-8 rounded-full bg-primary-container flex items-center justify-center overflow-hidden">
          <span className="material-symbols-outlined text-black" style={{ fontVariationSettings: "'FILL' 1" }}>
            account_circle
          </span>
        </div>
        <div>
          <h1 className="font-headline-lg text-headline-lg font-bold text-primary dark:text-primary leading-none text-xl">
            EdgeKeeper
          </h1>
          <p className="font-body-sm text-body-sm text-text-muted mt-1">Elite Trading AI</p>
        </div>
      </div>

      <button
        onClick={onNewChat}
        className="w-full py-2.5 px-4 rounded-lg flex items-center justify-center space-x-2 bg-transparent border border-glass-border text-text-bright hover:bg-glass-surface transition-colors mb-8 group cursor-pointer"
      >
        <span className="material-symbols-outlined group-hover:text-primary-container transition-colors">add</span>
        <span className="font-metric-md text-metric-md">New Chat</span>
      </button>

      <div className="flex-1 overflow-y-auto space-y-1 pr-2">
        <button
          onClick={() => {
            if (setActiveNav) setActiveNav('history');
            if (onOpenHistory) onOpenHistory();
          }}
          className={`w-full flex items-center space-x-3 px-3 py-2.5 rounded-lg font-medium transition-colors text-left ${
            activeNav === 'history' ? 'bg-glass-surface text-primary-container' : 'text-on-surface-variant hover:bg-glass-surface'
          }`}
        >
          <span className="material-symbols-outlined text-lg">history</span>
          <span>History</span>
        </button>

        <button
          onClick={() => setActiveNav && setActiveNav('analytics')}
          className={`w-full flex items-center space-x-3 px-3 py-2.5 rounded-lg font-medium transition-colors text-left ${
            activeNav === 'analytics' ? 'bg-glass-surface text-primary-container' : 'text-on-surface-variant hover:bg-glass-surface'
          }`}
        >
          <span className="material-symbols-outlined text-lg">analytics</span>
          <span>Analytics</span>
        </button>

        <button
          onClick={() => setActiveNav && setActiveNav('trades')}
          className={`w-full flex items-center space-x-3 px-3 py-2.5 rounded-lg font-medium transition-colors text-left ${
            activeNav === 'trades' ? 'bg-glass-surface text-primary-container' : 'text-on-surface-variant hover:bg-glass-surface'
          }`}
        >
          <span className="material-symbols-outlined text-lg">receipt_long</span>
          <span>Trades</span>
        </button>

        <button
          onClick={() => setActiveNav && setActiveNav('settings')}
          className={`w-full flex items-center space-x-3 px-3 py-2.5 rounded-lg font-medium transition-colors text-left ${
            activeNav === 'settings' ? 'bg-glass-surface text-primary-container' : 'text-on-surface-variant hover:bg-glass-surface'
          }`}
        >
          <span className="material-symbols-outlined text-lg">settings</span>
          <span>Settings</span>
        </button>
      </div>

      <div className="pt-4 border-t border-glass-border mt-auto">
        <div className="flex items-center justify-between text-xs text-text-muted font-metric-md">
          <span>v2.4.1</span>
          <span className="flex items-center">
            <span className="w-2 h-2 rounded-full bg-green-500 mr-2"></span>Online
          </span>
        </div>
      </div>
    </nav>
  );
};
