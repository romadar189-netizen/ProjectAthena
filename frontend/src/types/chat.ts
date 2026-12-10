export type MessageRole = "user" | "assistant";

export interface Message {
  role: MessageRole;
  content: string;
  created_at?: string;
}

export interface Conversation {
  conversation_id: string;
  created_at: string;
  message_count: number;
  last_message_at: string | null;
}

export interface ChatResponse {
  user_id: string;
  conversation_id: string;
  user_message: string;
  response: string;
  sources: {
    source: string;
    similarity: number;
    matched_chunks: number;
  }[];
}