
import { useEffect, useState } from "react";

import Sidebar from "./components/Sidebar";
import ChatWindow from "./components/ChatWindow";

import {
  sendMessage,
  getConversations,
  getConversationHistory,
  deleteConversation,
  login,
  register,
  logout,
  getToken,
} from "./services/api";

import type { Message, Conversation } from "./types/chat";

import "./App.css";

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isAuthLoading, setIsAuthLoading] = useState(true);
  const [isRegisterMode, setIsRegisterMode] = useState(false);

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);

  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Check existing session

  useEffect(() => {
    if (getToken()) {
      setIsAuthenticated(true);
    }

    setIsAuthLoading(false);
  }, []);

  // Handle expired session

  function expireSession() {
    logout();

    setIsAuthenticated(false);
    setConversations([]);
    setMessages([]);
    setActiveConversationId(null);

    setError("Сессия истекла. Войдите снова.");
  }

  function isUnauthorized(error: unknown) {
    return error instanceof Error && error.message.includes("401");
  }

  // Load conversations

  async function loadConversations() {
    try {
      const data = await getConversations();
      setConversations(data);
    } catch (error) {
      console.error("Ошибка загрузки диалогов:", error);

      if (isUnauthorized(error)) {
        expireSession();
        return;
      }

      setError("Не удалось загрузить список диалогов.");
    }
  }

  // Login / Register

  async function handleAuth(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError(null);
    setIsAuthLoading(true);

    try {
      if (isRegisterMode) {
        await register(username.trim(), password);
      }

      await login(username.trim(), password);

      setIsAuthenticated(true);
      setPassword("");
      setMessages([]);
      setActiveConversationId(null);

      await loadConversations();
    } catch (error) {
      console.error("Ошибка авторизации:", error);

      setError(
        error instanceof Error
          ? error.message
          : "Ошибка авторизации."
      );
    } finally {
      setIsAuthLoading(false);
    }
  }

  // Logout

  function handleLogout() {
    logout();

    setIsAuthenticated(false);
    setConversations([]);
    setMessages([]);
    setActiveConversationId(null);

    setUsername("");
    setPassword("");
    setError(null);
  }

  // Create new chat

  function handleNewChat() {
    setActiveConversationId(crypto.randomUUID());
    setMessages([]);
    setError(null);
  }

  // Open conversation

  async function handleSelectConversation(id: string) {
    if (isLoading) return;

    setActiveConversationId(id);
    setMessages([]);
    setError(null);

    try {
      const history = await getConversationHistory(id);
      setMessages(history);
    } catch (error) {
      console.error("Ошибка загрузки истории:", error);

      if (isUnauthorized(error)) {
        expireSession();
        return;
      }

      setError("Не удалось загрузить историю диалога.");
    }
  }

  // Send message

  async function handleSendMessage(message: string) {
    if (isLoading) return;

    const conversationId =
      activeConversationId ?? crypto.randomUUID();

    setActiveConversationId(conversationId);
    setError(null);

    const userMessage: Message = {
      role: "user",
      content: message,
    };

    setMessages((previous) => [...previous, userMessage]);
    setIsLoading(true);

    try {
      const result = await sendMessage(message, conversationId);

      const assistantMessage: Message = {
        role: "assistant",
        content: result.response,
      };

      setMessages((previous) => [...previous, assistantMessage]);

      await loadConversations();
    } catch (error) {
      console.error("Ошибка отправки сообщения:", error);

      if (isUnauthorized(error)) {
        expireSession();
        return;
      }

      setError(
        error instanceof Error
          ? error.message
          : "Не удалось получить ответ от Athena."
      );

      setMessages((previous) => previous.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  }

  // Delete conversation

  async function handleDeleteConversation(id: string) {
    if (isLoading) return;

    try {
      await deleteConversation(id);

      setConversations((previous) =>
        previous.filter(
          (conversation) => conversation.conversation_id !== id
        )
      );

      if (activeConversationId === id) {
        setActiveConversationId(null);
        setMessages([]);
      }
    } catch (error) {
      console.error("Ошибка удаления диалога:", error);

      if (isUnauthorized(error)) {
        expireSession();
        return;
      }

      setError("Не удалось удалить диалог.");
    }
  }

  // Loading screen

  if (isAuthLoading && !isAuthenticated) {
    return (
      <div className="app">
        <div className="auth-container">
          <p>Загрузка Athena...</p>
        </div>
      </div>
    );
  }

  // Authentication screen

  if (!isAuthenticated) {
    return (
      <div className="app">
        <div className="auth-container">
          <form className="auth-form" onSubmit={handleAuth}>
            <h1>Athena</h1>

            <p>
              {isRegisterMode
                ? "Создание аккаунта"
                : "Вход в аккаунт"}
            </p>

            <input
              type="text"
              placeholder="Имя пользователя"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              minLength={3}
              maxLength={30}
              required
            />

            <input
              type="password"
              placeholder="Пароль"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              minLength={8}
              maxLength={128}
              required
            />

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            <button type="submit" disabled={isAuthLoading}>
              {isAuthLoading
                ? "Подождите..."
                : isRegisterMode
                  ? "Зарегистрироваться"
                  : "Войти"}
            </button>

            <button
              type="button"
              className="auth-switch"
              onClick={() => {
                setIsRegisterMode(!isRegisterMode);
                setError(null);
              }}
            >
              {isRegisterMode
                ? "Уже есть аккаунт? Войти"
                : "Нет аккаунта? Зарегистрироваться"}
            </button>
          </form>
        </div>
      </div>
    );
  }

  // Main application

  return (
    <div className="app">
      <Sidebar
        conversations={conversations}
        activeConversationId={activeConversationId}
        onNewChat={handleNewChat}
        onSelectConversation={handleSelectConversation}
        onDeleteConversation={handleDeleteConversation}
      />

      <div className="main-content">
        <div className="app-header">
          <button onClick={handleLogout}>
            Выйти
          </button>
        </div>

        {error && (
          <div className="error-message">
            {error}
            <button onClick={() => setError(null)}>×</button>
          </div>
        )}

        <ChatWindow
          messages={messages}
          onSendMessage={handleSendMessage}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
}
