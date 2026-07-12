import { NavLink } from 'react-router-dom';
import {
  Scale, MessageSquareText, FileSearch2, History, Library, Settings, Moon, Sun,
} from 'lucide-react';
import { useTheme } from '../hooks/useTheme';

const NAV_ITEMS = [
  { to: '/', label: 'Home', icon: Scale, end: true },
  { to: '/chat', label: 'Chat', icon: MessageSquareText },
  { to: '/contracts', label: 'Contract Analyzer', icon: FileSearch2 },
  { to: '/knowledge-base', label: 'Knowledge Base', icon: Library },
  { to: '/history', label: 'History', icon: History },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export function Sidebar() {
  const { theme, toggleTheme } = useTheme();

  return (
    <aside className="hidden md:flex flex-col w-64 shrink-0 h-screen sticky top-0 border-r border-white/[0.06] bg-ink-950/60 backdrop-blur-sm px-4 py-6">
      <div className="flex items-center gap-2.5 px-2 mb-8">
        <div className="w-8 h-8 rounded-lg bg-seal/15 border border-dashed border-seal/40 flex items-center justify-center">
          <Scale size={16} className="text-seal-light" />
        </div>
        <span className="font-display text-lg font-semibold text-paper-100 tracking-tight">
          LexAI
        </span>
      </div>

      <nav className="flex-1 flex flex-col gap-1">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors duration-150 ${
                isActive
                  ? 'bg-seal/10 text-seal-light border border-seal/20'
                  : 'text-paper-200/70 hover:text-paper-100 hover:bg-white/5 border border-transparent'
              }`
            }
          >
            <Icon size={17} strokeWidth={2} />
            {label}
          </NavLink>
        ))}
      </nav>

      <button
        onClick={toggleTheme}
        className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-paper-200/70 hover:text-paper-100 hover:bg-white/5 transition-colors duration-150"
      >
        {theme === 'dark' ? <Sun size={17} /> : <Moon size={17} />}
        {theme === 'dark' ? 'Light mode' : 'Dark mode'}
      </button>

      <div className="mt-4 px-3 text-[11px] leading-relaxed text-muted font-mono">
        Grounded in BNS · BNSS · BSA
      </div>
    </aside>
  );
}
