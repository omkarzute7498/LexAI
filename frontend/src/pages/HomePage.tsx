import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { ArrowRight, Scale, MessageSquareText, FileSearch2, Library } from 'lucide-react';

const EXAMPLE_QUERIES = [
  { text: '"My neighbour stole my bike."', tag: 'BNS §303' },
  { text: '"My company is not paying my salary."', tag: 'Civil / Labour' },
  { text: '"I signed an NDA — what does this clause mean?"', tag: 'Contract' },
  { text: '"I got cheated online."', tag: 'BNS §318' },
];

const FEATURES = [
  {
    icon: MessageSquareText,
    title: 'Legal Chatbot',
    description: 'Describe a situation in plain English, Hindi, or Marathi — get grounded, cited guidance.',
    to: '/chat',
  },
  {
    icon: FileSearch2,
    title: 'Contract Analyzer',
    description: 'Upload a contract to detect risky clauses, missing terms, and get a plain-language summary.',
    to: '/contracts',
  },
  {
    icon: Library,
    title: 'Knowledge Base',
    description: 'Search the full text of the BNS, BNSS, and BSA directly — no paraphrasing, no guessing.',
    to: '/knowledge-base',
  },
];

export function HomePage() {
  return (
    <div className="max-w-4xl mx-auto px-6 py-16">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center gap-2 mb-6">
          <div className="w-10 h-10 rounded-xl bg-seal/15 border border-dashed border-seal/40 flex items-center justify-center">
            <Scale size={20} className="text-seal-light" />
          </div>
          <span className="font-mono text-xs text-muted tracking-widest uppercase">
            Bharatiya Nyaya Sanhita · Nagarik Suraksha Sanhita · Sakshya Adhiniyam
          </span>
        </div>

        <h1 className="font-display text-5xl md:text-6xl font-semibold text-paper-100 leading-[1.05] mb-6">
          Every answer traces
          <br />
          back to the <span className="text-seal-light">actual statute.</span>
        </h1>

        <p className="text-lg text-paper-200/70 max-w-xl mb-10 leading-relaxed">
          LexAI is an AI legal assistant grounded entirely in the text of India's
          three new criminal law codes — no invented sections, no guessed
          citations. Describe what happened; it retrieves the provisions that
          actually apply.
        </p>

        <div className="flex flex-wrap gap-3 mb-16">
          <Link to="/chat" className="btn-primary">
            Start a conversation <ArrowRight size={16} />
          </Link>
          <Link to="/knowledge-base" className="btn-ghost border border-white/10">
            Search the statutes
          </Link>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3, duration: 0.6 }}
        className="glass-panel rounded-xl2 p-6 mb-16"
      >
        <p className="font-mono text-[11px] text-muted uppercase tracking-wider mb-4">
          Try asking
        </p>
        <div className="grid sm:grid-cols-2 gap-3">
          {EXAMPLE_QUERIES.map((q, i) => (
            <Link
              key={i}
              to="/chat"
              className="flex items-center justify-between gap-3 rounded-xl border border-white/[0.06] bg-ink-700/40 px-4 py-3 hover:border-seal/30 hover:bg-seal/[0.05] transition-colors duration-150 group"
            >
              <span className="text-sm text-paper-200/90">{q.text}</span>
              <span className="seal-chip shrink-0 opacity-70 group-hover:opacity-100">{q.tag}</span>
            </Link>
          ))}
        </div>
      </motion.div>

      <div className="grid sm:grid-cols-3 gap-4">
        {FEATURES.map(({ icon: Icon, title, description, to }, i) => (
          <motion.div
            key={title}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 + i * 0.08, duration: 0.4 }}
          >
            <Link
              to={to}
              className="block h-full rounded-xl2 border border-white/[0.06] bg-ink-800/40 p-5 hover:border-seal/25 hover:bg-ink-800/70 transition-colors duration-150"
            >
              <Icon size={20} className="text-seal-light mb-3" />
              <h3 className="font-display text-base font-semibold text-paper-100 mb-1.5">
                {title}
              </h3>
              <p className="text-sm text-paper-200/60 leading-relaxed">{description}</p>
            </Link>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
