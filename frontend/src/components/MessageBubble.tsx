import { motion } from 'framer-motion';
import { BookMarked, FileText, ListChecks, Gauge } from 'lucide-react';
import type { ReactNode, ElementType } from 'react';
import type { ChatMessage } from '../types';

function SealChip({ children }: { children: ReactNode }) {
  return <span className="seal-chip">{children}</span>;
}

function StructuredSection({
  icon: Icon,
  title,
  children,
}: {
  icon: ElementType;
  title: string;
  children: ReactNode;
}) {
  return (
    <div className="mt-3 first:mt-0">
      <div className="flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-wider text-muted mb-1.5">
        <Icon size={12} />
        {title}
      </div>
      <div className="text-sm text-paper-200/90 leading-relaxed">{children}</div>
    </div>
  );
}

export function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === 'user';

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}
    >
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 ${
          isUser
            ? 'bg-seal/90 text-paper-50 rounded-br-md'
            : 'glass-panel rounded-bl-md text-paper-100'
        }`}
      >
        <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>

        {message.structured && (
          <div className="mt-3 pt-3 border-t border-white/10">
            {message.structured.possible_legal_area !== 'N/A' && (
              <StructuredSection icon={BookMarked} title="Possible Legal Area">
                {message.structured.possible_legal_area}
              </StructuredSection>
            )}

            {message.structured.possible_applicable_provisions?.length > 0 && (
              <StructuredSection icon={FileText} title="Possible Applicable Provisions">
                <div className="flex flex-wrap gap-1.5">
                  {message.structured.possible_applicable_provisions.map((p, i) => (
                    <SealChip key={i}>{p}</SealChip>
                  ))}
                </div>
              </StructuredSection>
            )}

            {message.structured.suggested_next_steps?.length > 0 && (
              <StructuredSection icon={ListChecks} title="Suggested Next Steps">
                <ul className="list-disc list-inside space-y-1">
                  {message.structured.suggested_next_steps.map((step, i) => (
                    <li key={i}>{step}</li>
                  ))}
                </ul>
              </StructuredSection>
            )}

            <StructuredSection icon={Gauge} title="Confidence">
              {message.structured.confidence}
            </StructuredSection>

            <p className="mt-3 pt-2 border-t border-white/5 text-[11px] text-muted leading-relaxed">
              {message.structured.legal_disclaimer}
            </p>
          </div>
        )}
      </div>
    </motion.div>
  );
}
