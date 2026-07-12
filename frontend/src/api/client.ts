import type {
  ChatResponse,
  ConversationSummary,
  CrimeAnalysisResult,
  SearchResult,
} from '../types';

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API error ${res.status}: ${body}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  sendChatMessage: (message: string, conversationId?: string) =>
    request<ChatResponse>('/api/chat', {
      method: 'POST',
      body: JSON.stringify({ message, conversation_id: conversationId ?? null }),
    }),

  analyzeCrime: (incidentDescription: string) =>
    request<CrimeAnalysisResult>('/api/crime/analyze', {
      method: 'POST',
      body: JSON.stringify({ incident_description: incidentDescription }),
    }),

  searchKnowledgeBase: (query: string, act?: string) =>
    request<{ query: string; results: SearchResult[] }>(
      `/api/search?q=${encodeURIComponent(query)}${act ? `&act=${act}` : ''}`
    ),

  listConversations: () => request<ConversationSummary[]>('/api/history'),

  getConversation: (id: string) =>
    request<{
      id: string;
      title: string;
      messages: { id: string; role: string; content: string; meta: any; created_at: string }[];
    }>(`/api/history/${id}`),

  deleteConversation: (id: string) =>
    request<{ status: string }>(`/api/history/${id}`, { method: 'DELETE' }),

  health: () => request<{ status: string }>('/api/health'),
};
