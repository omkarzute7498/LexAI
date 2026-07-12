import { useCallback, useState } from 'react';
import { api } from '../api/client';
import type { ChatMessage } from '../types';

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sendMessage = useCallback(
    async (text: string) => {
      if (!text.trim() || isSending) return;
      setError(null);

      const userMessage: ChatMessage = {
        id: `local-${Date.now()}`,
        role: 'user',
        content: text,
        createdAt: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, userMessage]);
      setIsSending(true);

      try {
        const response = await api.sendChatMessage(text, conversationId);
        setConversationId(response.conversation_id);
        const assistantMessage: ChatMessage = {
          id: `local-${Date.now()}-a`,
          role: 'assistant',
          content: response.summary,
          structured: response,
          createdAt: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, assistantMessage]);
      } catch (err) {
        setError(
          err instanceof Error
            ? `${err.message} — is the backend running at the configured API URL?`
            : 'Something went wrong reaching LexAI.'
        );
      } finally {
        setIsSending(false);
      }
    },
    [conversationId, isSending]
  );

  const resetConversation = useCallback(() => {
    setMessages([]);
    setConversationId(undefined);
    setError(null);
  }, []);

  return { messages, sendMessage, isSending, error, conversationId, resetConversation };
}
