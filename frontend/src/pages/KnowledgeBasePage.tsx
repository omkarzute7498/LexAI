import { useState } from 'react';
import type { FormEvent } from 'react';
import { Search, Loader2 } from 'lucide-react';
import { api } from '../api/client';
import type { SearchResult } from '../types';

const ACT_FILTERS = [
  { code: undefined, label: 'All Acts' },
  { code: 'BNS', label: 'BNS' },
  { code: 'BNSS', label: 'BNSS' },
  { code: 'BSA', label: 'BSA' },
];

export function KnowledgeBasePage() {
  const [query, setQuery] = useState('');
  const [actFilter, setActFilter] = useState<string | undefined>(undefined);
  const [results, setResults] = useState<SearchResult[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasSearched, setHasSearched] = useState(false);

  const runSearch = async (e: FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setIsSearching(true);
    setError(null);
    setHasSearched(true);
    try {
      const response = await api.searchKnowledgeBase(query, actFilter);
      setResults(response.results);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed.');
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-6 py-10">
      <h1 className="font-display text-3xl font-semibold text-paper-100 mb-2">Knowledge Base</h1>
      <p className="text-sm text-paper-200/60 mb-6">
        Search the full text of the BNS, BNSS, and BSA directly.
      </p>

      <form onSubmit={runSearch} className="mb-4">
        <div className="flex items-center gap-2">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. confession made to a police officer"
            className="input-field"
          />
          <button type="submit" className="btn-primary shrink-0" disabled={isSearching}>
            {isSearching ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
          </button>
        </div>
        <div className="flex gap-2 mt-3">
          {ACT_FILTERS.map(({ code, label }) => (
            <button
              key={label}
              type="button"
              onClick={() => setActFilter(code)}
              className={`px-3 py-1.5 rounded-full text-xs font-mono border transition-colors ${
                actFilter === code
                  ? 'border-seal/50 bg-seal/10 text-seal-light'
                  : 'border-white/10 text-paper-200/60 hover:border-white/20'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300 mb-4">
          {error}
        </div>
      )}

      <div className="space-y-3">
        {results.map((r, i) => (
          <div key={i} className="glass-panel rounded-xl p-4">
            <div className="flex items-center gap-2 mb-2">
              <span className="seal-chip">
                {r.act_code} §{r.section_number}
              </span>
              <span className="text-[11px] text-muted font-mono">p.{r.page_number}</span>
              <span className="text-[11px] text-muted font-mono ml-auto">
                relevance {(r.score * 100).toFixed(0)}%
              </span>
            </div>
            <p className="text-sm text-paper-200/85 leading-relaxed">{r.text}</p>
          </div>
        ))}

        {hasSearched && !isSearching && results.length === 0 && !error && (
          <p className="text-sm text-muted text-center py-8">
            No matching provisions found. Try rephrasing your search.
          </p>
        )}
      </div>
    </div>
  );
}
