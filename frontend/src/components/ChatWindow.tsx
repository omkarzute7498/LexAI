import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { Send, Loader2 } from 'lucide-react';
import { MessageBubble } from './MessageBubble';
import type { ChatMessage } from '../types';

interface ChatWindowProps {
  messages: ChatMessage[];
  onSend: (text: string) => void;
  isSending: boolean;
  error: string | null;
}

export function ChatWindow({ messages, onSend, isSending, error }: ChatWindowProps) {
  const [draft, setDraft] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isSending]);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!draft.trim()) return;
    onSend(draft);
    setDraft('');
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto px-2 py-4 space-y-4">
        {messages.length === 0 && (
          <div className="h-full flex flex-col items-center justify-center text-center px-8 text-paper-200/60">
            <p className="font-display text-xl mb-2 text-paper-100">
              What's going on?
            </p>
            <p className="text-sm max-w-md">
              Describe your situation in your own words — "my neighbour stole my
              bike," "I signed an NDA," "my company isn't paying my salary."
              LexAI will look it up against the actual text of Indian law.
            </p>
          </div>
        )}

        {messages.map((m) => (
          <MessageBubble key={m.id} message={m} />
        ))}

        {isSending && (
          <div className="flex items-center gap-2 text-sm text-muted px-4">
            <Loader2 size={14} className="animate-spin" />
            Searching the Bharatiya Nyaya Sanhita, Nagarik Suraksha Sanhita, and Sakshya Adhiniyam...
          </div>
        )}

        {error && (
          <div className="rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
            {error}
          </div>
        )}

        <div ref={scrollRef} />
      </div>

      <form onSubmit={handleSubmit} className="flex items-center gap-2 p-3 border-t border-white/[0.06]">
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Describe what happened..."
          className="input-field"
          disabled={isSending}
        />
        <button type="submit" className="btn-primary shrink-0" disabled={isSending || !draft.trim()}>
          <Send size={16} />
        </button>
      </form>
    </div>
  );
}
