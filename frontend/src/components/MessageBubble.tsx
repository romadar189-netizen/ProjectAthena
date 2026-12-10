
import { Bot, User } from "lucide-react";
import type { Message } from "../types/chat";

interface MessageBubbleProps {
  message: Message;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isAssistant = message.role === "assistant";

  return (
    <div className={`message-row ${isAssistant ? "assistant" : "user"}`}>
      <div className="message-avatar">
        {isAssistant ? <Bot size={18} /> : <User size={18} />}
      </div>

      <div className="message-content">
        <span className="message-author">
          {isAssistant ? "Athena" : "Ты"}
        </span>

        <div className="message-text">
          {message.content}
        </div>
      </div>
    </div>
  );
}
