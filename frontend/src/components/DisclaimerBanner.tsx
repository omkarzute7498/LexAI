import { ShieldAlert } from 'lucide-react';

export function DisclaimerBanner() {
  return (
    <div className="flex items-start gap-2.5 rounded-xl border border-dashed border-gilt/30 bg-gilt/[0.06] px-4 py-3 text-xs text-paper-200/80">
      <ShieldAlert size={15} className="text-gilt shrink-0 mt-0.5" />
      <p>
        LexAI provides general legal information only and does not replace a
        qualified advocate. Always confirm anything important with a licensed
        legal professional before acting on it.
      </p>
    </div>
  );
}
