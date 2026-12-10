
import { Plus, MessageSquare, Trash2, Bot } from "lucide-react";
import type { Conversation } from "../types/chat";

interface SidebarProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  onNewChat: () => void;
  onSelectConversation: (id: string) => void;
  onDeleteConversation: (id: string) => void;
}

export default function Sidebar({
  conversations,
  activeConversationId,
  onNewChat,
  onSelectConversation,
  onDeleteConversation,
}: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="brand">
          <div className="brand-icon">
            <Bot size={22} />
          </div>
          <span>ATHENA</span>
        </div>

        <button className="new-chat-button" onClick={onNewChat}>
          <Plus size={18} />
          <span>Новый чат</span>
        </button>
      </div>

      <div className="conversation-list">
        <p className="sidebar-section-title">ИСТОРИЯ</p>

        {conversations.length === 0 ? (
          <p className="empty-sidebar">Пока нет диалогов</p>
        ) : (
          conversations.map((conversation) => (
            <div
              key={conversation.conversation_id}
              className={`conversation-item ${
                activeConversationId === conversation.conversation_id
                  ? "active"
                  : ""
              }`}
            >
              <button
                className="conversation-select"
                onClick={() =>
                  onSelectConversation(conversation.conversation_id)
                }
                title={conversation.conversation_id}
              >
                <MessageSquare size={16} />
                <span>
                  {conversation.conversation_id.slice(0, 18)}
                </span>
              </button>

              <button
                className="delete-chat-button"
                onClick={() =>
                  onDeleteConversation(conversation.conversation_id)
                }
                aria-label="Удалить диалог"
                title="Удалить диалог"
              >
                <Trash2 size={15} />
              </button>
            </div>
          ))
        )}
      </div>

      <div className="sidebar-footer">
        <span className="status-indicator" />
        <span>ATHENA AI</span>
        <span className="version">MVP</span>
      </div>
    </aside>
  );
}
