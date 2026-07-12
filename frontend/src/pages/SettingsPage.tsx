import { Moon, Sun, Server } from 'lucide-react';
import { useTheme } from '../hooks/useTheme';

export function SettingsPage() {
  const { theme, toggleTheme } = useTheme();
  const apiBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  return (
    <div className="max-w-xl mx-auto px-6 py-10">
      <h1 className="font-display text-3xl font-semibold text-paper-100 mb-6">Settings</h1>

      <div className="glass-panel rounded-xl2 p-5 mb-4">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-paper-100">Appearance</p>
            <p className="text-xs text-muted mt-0.5">Toggle between dark and light mode.</p>
          </div>
          <button onClick={toggleTheme} className="btn-ghost border border-white/10">
            {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
            {theme === 'dark' ? 'Light' : 'Dark'}
          </button>
        </div>
      </div>

      <div className="glass-panel rounded-xl2 p-5">
        <div className="flex items-start gap-3">
          <Server size={16} className="text-seal-light mt-0.5" />
          <div>
            <p className="text-sm font-medium text-paper-100">Backend connection</p>
            <p className="text-xs text-muted mt-0.5 font-mono">{apiBase}</p>
            <p className="text-xs text-muted mt-2 leading-relaxed">
              Set <code className="font-mono">VITE_API_BASE_URL</code> in a{' '}
              <code className="font-mono">.env</code> file to point at a different
              backend instance.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
