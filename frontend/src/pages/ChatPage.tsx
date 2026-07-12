import { ChatWindow } from '../components/ChatWindow';
import { DisclaimerBanner } from '../components/DisclaimerBanner';
import { useChat } from '../hooks/useChat';

export function ChatPage() {
  const { messages, sendMessage, isSending, error } = useChat();

  return (
    <div className="flex flex-col h-screen max-w-3xl mx-auto w-full px-4">
      <div className="pt-6 pb-4">
        <DisclaimerBanner />
      </div>
      <div className="flex-1 min-h-0 glass-panel rounded-xl2 mb-6">
        <ChatWindow messages={messages} onSend={sendMessage} isSending={isSending} error={error} />
      </div>
    </div>
  );
}
