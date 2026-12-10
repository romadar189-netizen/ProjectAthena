
import { useEffect, useRef } from "react";
import { Bot } from "lucide-react";
import type { Message } from "../types/chat";
import MessageBubble from "./MessageBubble";
import ChatInput from "./ChatInput";

interface ChatWindowProps {
  messages: Message[];
  onSendMessage: (message: string) => void;
  isLoading: boolean;
}

export default function ChatWindow({
  messages,
  onSendMessage,
  isLoading,
}: ChatWindowProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, isLoading]);

  return (
    <main className="chat-window">
      <header className="chat-header">
        <div>
          <h2>Athena</h2>
          <span>AI Assistant</span>
        </div>

        <div className="connection-status">
          <span className="status-indicator" />
          Backend
        </div>
      </header>

      <div className="messages-container">
        {messages.length === 0 ? (
          <div className="welcome-screen">
            <div className="welcome-icon">
              <Bot size={32} />
            </div>

            <h1>Чем могу помочь?</h1>
            <p>
              Я Athena — твой AI-ассистент. Напиши сообщение,
              чтобы начать диалог.
            </p>
          </div>
        ) : (
          messages.map((message, index) => (
            <MessageBubble
              key={`${message.created_at ?? "message"}-${index}`}
              message={message}
            />
          ))
        )}

        {isLoading && (
          <div className="typing-indicator">
            <span />
            <span />
            <span />
            <p>Athena думает...</p>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-wrapper">
        <ChatInput
          onSend={onSendMessage}
          disabled={isLoading}
        />
        <p className="input-disclaimer">
          Athena может допускать ошибки. Проверяй важную информацию.
        </p>
      </div>
    </main>
  );
}
