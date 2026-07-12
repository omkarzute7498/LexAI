import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { MessageSquareText, Trash2 } from 'lucide-react';
import { api } from '../api/client';
import type { ConversationSummary } from '../types';

export function HistoryPage() {
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const data = await api.listConversations();
      setConversations(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load history.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleDelete = async (id: string) => {
    await api.deleteConversation(id);
    setConversations((prev) => prev.filter((c) => c.id !== id));
  };

  return (
    <div className="max-w-2xl mx-auto px-6 py-10">
      <h1 className="font-display text-3xl font-semibold text-paper-100 mb-6">History</h1>

      {loading && <p className="text-sm text-muted">Loading conversations...</p>}
      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
          {error}
        </div>
      )}

      {!loading && !error && conversations.length === 0 && (
        <p className="text-sm text-muted">
          No conversations yet. Start one from the{' '}
          <Link to="/chat" className="text-seal-light underline">
            Chat
          </Link>{' '}
          page.
        </p>
      )}

      <div className="space-y-2">
        {conversations.map((c) => (
          <div
            key={c.id}
            className="flex items-center gap-3 glass-panel rounded-xl px-4 py-3 hover:border-seal/25 transition-colors"
          >
            <MessageSquareText size={16} className="text-seal-light shrink-0" />
            <div className="flex-1 min-w-0">
              <p className="text-sm text-paper-100 truncate">{c.title}</p>
              <p className="text-[11px] text-muted font-mono">
                {c.message_count} messages · {new Date(c.updated_at).toLocaleString()}
              </p>
            </div>
            <button
              onClick={() => handleDelete(c.id)}
              className="text-muted hover:text-red-400 transition-colors p-1"
              aria-label="Delete conversation"
            >
              <Trash2 size={15} />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
