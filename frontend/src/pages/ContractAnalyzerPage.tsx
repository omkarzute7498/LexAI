import { FileSearch2, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';

export function ContractAnalyzerPage() {
  return (
    <div className="max-w-2xl mx-auto px-6 py-16 text-center">
      <div className="w-14 h-14 mx-auto rounded-xl2 bg-seal/10 border border-dashed border-seal/40 flex items-center justify-center mb-6">
        <FileSearch2 size={26} className="text-seal-light" />
      </div>
      <h1 className="font-display text-3xl font-semibold text-paper-100 mb-3">
        Contract Analyzer — Phase 2
      </h1>
      <p className="text-sm text-paper-200/70 leading-relaxed max-w-md mx-auto mb-8">
        Contract upload, clause detection, risk scoring, and plain-language
        summaries are being built as their own subsystem so they get the same
        depth as the chatbot and RAG pipeline, rather than a shortcut bolted
        onto Phase 1. In the meantime, you can paste a specific clause into
        Chat and ask LexAI to explain it against the current knowledge base.
      </p>
      <Link to="/chat" className="btn-primary">
        Ask about a clause in Chat <ArrowRight size={16} />
      </Link>
    </div>
  );
}
