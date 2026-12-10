
import type {
  ChatResponse,
  Conversation,
  Message,
} from "../types/chat";

const API_URL = import.meta.env.DEV ? "/api" : "";

const TOKEN_KEY = "athena_access_token";

// Types

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user_id: number;
  username: string;
}

export interface RegisterResponse {
  message: string;
  user_id: number;
  username: string;
}

// Token management

export function getToken(): string | null {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function logout(): void {
  sessionStorage.removeItem(TOKEN_KEY);
}

// Common request headers

function getAuthHeaders(): HeadersInit {
  const token = getToken();

  if (!token) {
    throw new Error("Необходимо войти в аккаунт");
  }

  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
}

// Register

export async function register(
  username: string,
  password: string
): Promise<RegisterResponse> {
  const response = await fetch(`${API_URL}/auth/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      username,
      password,
    }),
  });

  if (!response.ok) {
    throw new Error(`Ошибка регистрации: ${response.status}`);
  }

  return response.json();
}

// Login

export async function login(
  username: string,
  password: string
): Promise<AuthResponse> {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      username,
      password,
    }),
  });

  if (!response.ok) {
    throw new Error(`Ошибка входа: ${response.status}`);
  }

  const data: AuthResponse = await response.json();

  sessionStorage.setItem(TOKEN_KEY, data.access_token);

  return data;
}

// Chat

export async function sendMessage(
  message: string,
  conversationId: string
): Promise<ChatResponse> {
  const response = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: getAuthHeaders(),
    body: JSON.stringify({
      message,
      conversation_id: conversationId,
    }),
  });

  if (!response.ok) {
    throw new Error(`Ошибка отправки сообщения: ${response.status}`);
  }

  return response.json();
}

// Get conversations

export async function getConversations(): Promise<Conversation[]> {
  const response = await fetch(
    `${API_URL}/conversations?limit=50`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    throw new Error(`Ошибка загрузки диалогов: ${response.status}`);
  }

  const data = await response.json();

  return data.conversations;
}

// Get conversation history

export async function getConversationHistory(
  conversationId: string
): Promise<Message[]> {
  const response = await fetch(
    `${API_URL}/conversations/${encodeURIComponent(conversationId)}`,
    {
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    throw new Error(`Ошибка загрузки истории: ${response.status}`);
  }

  const data = await response.json();

  return data.messages;
}

// Delete conversation

export async function deleteConversation(
  conversationId: string
): Promise<void> {
  const response = await fetch(
    `${API_URL}/conversations/${encodeURIComponent(conversationId)}`,
    {
      method: "DELETE",
      headers: getAuthHeaders(),
    }
  );

  if (!response.ok) {
    throw new Error(`Ошибка удаления диалога: ${response.status}`);
  }
}
