import { useState, useRef, useEffect } from 'react';
import Message from './Message';
import MessageInput from './MessageInput';
import ModeSelector from './ModeSelector';
import { createConversation, sendMessage as sendConversationMessage } from '../services/conversationService';

function Chat({ serverStatus, modelStatus, selectedMode, onModeChange, currentConversation, onConversationCreated }) {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load conversation when currentConversation changes
  useEffect(() => {
    if (currentConversation) {
      // Don't reset messages if this is the conversation we're actively chatting in
      // (happens when new conversation is created and immediately set as current)
      if (currentConversation.id === conversationId) {
        return;
      }
      
      setConversationId(currentConversation.id);
      
      // Backend returns messages with role, content, data, mode, timestamp
      // User messages have: role='user', content
      // Assistant messages have: role='assistant', data, mode
      if (currentConversation.messages && currentConversation.messages.length > 0) {
        const transformedMessages = currentConversation.messages.map((msg) => {
          if (msg.role === 'user') {
            return {
              role: 'user',
              content: msg.content,
              timestamp: msg.timestamp,
            };
          } else {
            // Assistant message
            return {
              role: 'assistant',
              data: msg.data,
              mode: msg.mode,
              timestamp: msg.timestamp,
            };
          }
        });
        setMessages(transformedMessages);
      } else {
        setMessages([]);
      }
    } else {
      setConversationId(null);
      setMessages([]);
    }
  }, [currentConversation, conversationId]);

  const handleSendMessage = async (content) => {
    // Create conversation if it doesn't exist
    let convId = conversationId;
    
    if (!convId) {
      const title = content.substring(0, 50);
      const result = await createConversation(title, selectedMode);
      
      if (result.success) {
        convId = result.data.id;
        setConversationId(convId);
        onConversationCreated?.(result.data);
      } else {
        const errorMessage = {
          role: 'assistant',
          content: `Error creating conversation: ${result.error}`,
          timestamp: new Date().toISOString(),
          error: true,
        };
        setMessages((prev) => [...prev, errorMessage]);
        return;
      }
    }

    // Add user message to UI immediately
    const userMessage = {
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // Send message to backend (saves to MongoDB) with current mode
      const result = await sendConversationMessage(convId, content, selectedMode);

      if (result.success) {
        const { assistant_message } = result.data;
        const assistantMsg = {
          role: 'assistant',
          data: assistant_message.data,
          mode: assistant_message.mode,
          timestamp: assistant_message.timestamp,
        };
        setMessages((prev) => [...prev, assistantMsg]);
      } else {
        const errorMessage = {
          role: 'assistant',
          content: `Error: ${result.error}`,
          timestamp: new Date().toISOString(),
          error: true,
        };
        setMessages((prev) => [...prev, errorMessage]);
      }
    } catch (error) {
      const errorMessage = {
        role: 'assistant',
        content: `Unexpected error: ${error.message}`,
        timestamp: new Date().toISOString(),
        error: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col min-h-0 bg-gradient-to-b from-gray-50 to-white">
      {/* Mode Selector - Fixed below header */}
      <div className="flex-shrink-0">
        <ModeSelector
          selectedMode={selectedMode}
          onModeChange={onModeChange}
          modelStatus={modelStatus}
        />
      </div>

      {/* Messages Area - Scrollable */}
      <div className="flex-1 overflow-y-auto px-4 md:px-6 py-6">
        <div className="max-w-4xl mx-auto">
          {messages.length === 0 && (
            <div className="text-center py-12 md:py-20">
              <div className="inline-block w-20 h-20 md:w-24 md:h-24 bg-gradient-to-br from-blue-500 via-blue-600 to-indigo-600 rounded-2xl flex items-center justify-center mb-6 shadow-2xl animate-pulse">
                <svg className="w-12 h-12 md:w-14 md:h-14 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M2 5a2 2 0 012-2h7a2 2 0 012 2v4a2 2 0 01-2 2H9l-3 3v-3H4a2 2 0 01-2-2V5z" />
                  <path d="M15 7v2a4 4 0 01-4 4H9.828l-1.766 1.767c.28.149.599.233.938.233h2l3 3v-3h2a2 2 0 002-2V9a2 2 0 00-2-2h-1z" />
                </svg>
              </div>
              <h2 className="text-2xl md:text-4xl font-bold text-gray-800 mb-3 bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
                Welcome to CampusAssist AI
              </h2>
              <p className="text-base md:text-lg text-gray-600 mb-6">Ask me anything about campus life, academics, or services!</p>
              <div className="flex flex-wrap justify-center gap-3 max-w-2xl mx-auto">
                <div className="bg-white rounded-xl px-4 py-3 shadow-md border border-gray-200 hover:shadow-lg transition-shadow">
                  <p className="text-sm text-gray-700">📚 "What are the library hours?"</p>
                </div>
                <div className="bg-white rounded-xl px-4 py-3 shadow-md border border-gray-200 hover:shadow-lg transition-shadow">
                  <p className="text-sm text-gray-700">💰 "How do I apply for scholarships?"</p>
                </div>
                <div className="bg-white rounded-xl px-4 py-3 shadow-md border border-gray-200 hover:shadow-lg transition-shadow">
                  <p className="text-sm text-gray-700">🎓 "Tell me about campus facilities"</p>
                </div>
              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <Message key={index} message={message} />
          ))}

          {isLoading && (
            <div className="flex justify-start mb-6">
              <div className="flex gap-3">
                <div className="flex-shrink-0 w-10 h-10 md:w-12 md:h-12 rounded-full bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center shadow-lg">
                  <svg className="w-6 h-6 md:w-7 md:h-7 text-white animate-pulse" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M10.394 2.08a1 1 0 00-.788 0l-7 3a1 1 0 000 1.84L5.25 8.051a.999.999 0 01.356-.257l4-1.714a1 1 0 11.788 1.838L7.667 9.088l1.94.831a1 1 0 00.787 0l7-3a1 1 0 000-1.838l-7-3z"/>
                  </svg>
                </div>
                <div className="bg-white border-2 border-blue-200 shadow-lg rounded-2xl px-5 py-3 flex items-center gap-3 animate-pulse">
                  <div className="flex gap-1.5">
                    <div className="w-2.5 h-2.5 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                    <div className="w-2.5 h-2.5 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-2.5 h-2.5 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                  </div>
                  <span className="text-sm font-medium text-blue-700">AI is thinking...</span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Message Input - Fixed at bottom */}
      <div className="flex-shrink-0">
        <MessageInput
          onSendMessage={handleSendMessage}
          isLoading={isLoading}
          disabled={serverStatus === 'offline'}
        />
      </div>
    </div>
  );
}

export default Chat;
