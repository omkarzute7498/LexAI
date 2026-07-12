export interface KnowledgeSource {
  act: string;
  section: string;
  page: number;
}

export interface ChatResponse {
  conversation_id: string;
  summary: string;
  reasoning: string;
  possible_legal_area: string;
  possible_applicable_provisions: string[];
  relevant_knowledge_source: KnowledgeSource[];
  recommended_documents: string[];
  suggested_next_steps: string[];
  confidence: string;
  legal_disclaimer: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  structured?: ChatResponse;
  createdAt: string;
}

export interface ConversationSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface CrimeAnalysisProvision {
  act: string;
  section: string;
  excerpt: string;
  relevance_score: number;
}

export interface CrimeAnalysisResult {
  incident_summary: string;
  predicted_legal_category: string;
  category_confidence: number;
  possible_applicable_provisions: CrimeAnalysisProvision[];
  provisions_disclaimer: string;
  required_documents: string[];
  possible_authority: string;
  suggested_next_steps: string[];
}

export interface SearchResult {
  act_code: string;
  act_name: string;
  section_number: string;
  chapter?: string;
  part?: string;
  page_number: number;
  text: string;
  score: number;
}
