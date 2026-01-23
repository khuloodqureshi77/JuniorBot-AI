import React, { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm      from 'remark-gfm';
import { motion } from 'framer-motion';
import styled from 'styled-components';

const API_BASE = 'http://127.0.0.1:8000';

const Sidebar = React.memo(({ onNewChat, savedChats, onSelectHistory, onDeleteHistory, onToggleSidebar }) => {
  console.log('🔄 Sidebar re-rendering, savedChats length:', savedChats?.length);
  
  // Memoize the chat list to prevent unnecessary re-renders
  const chatList = React.useMemo(() => {
    if (!savedChats || savedChats.length === 0) {
      return <li className="text-gray-400 text-sm">No history yet</li>;
    }

    return savedChats.map((chat, idx) => {
      // Find the first user message to use as the chat title
      const firstUserMessage = chat.find(msg => msg.isUser && msg.text.trim());
      const topic = chat[0]?.topic || 'General';
      const messageCount = chat.length;
      
      let chatTitle;
      if (firstUserMessage) {
        // For conversations with multiple messages, show a better title
        if (messageCount > 2) {
          // Show topic and message count for longer conversations
          chatTitle = `${topic} Conversation (${messageCount} messages)`;
        } else {
          // Show first message for short conversations
          const shortText = firstUserMessage.text.slice(0, 30);
          chatTitle = `${shortText}${firstUserMessage.text.length > 30 ? '...' : ''}`;
        }
      } else {
        chatTitle = `${topic} Chat`;
      }
      
      // Get the last message timestamp from the stored data
      const lastMessage = chat[chat.length - 1];
      let timestamp;
      
      if (lastMessage?.timestamp) {
        // Convert stored timestamp to readable format
        const date = new Date(lastMessage.timestamp);
        timestamp = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        // Debug: log the timestamp to see what's happening
        console.log(`Chat ${idx}: Original timestamp: ${lastMessage.timestamp}, Formatted: ${timestamp}`);
      } else {
        // Fallback for messages without timestamp (shouldn't happen now)
        timestamp = 'Unknown';
        console.log(`Chat ${idx}: No timestamp found for message:`, lastMessage);
      }
      
      return (
        <li
          key={`chat-${idx}-${lastMessage?.timestamp || 'no-timestamp'}`}
          className="bg-gray-100 hover:bg-blue-100 cursor-pointer rounded px-3 py-2 text-sm truncate flex flex-col gap-1 group"
          title={`${chatTitle} (${messageCount} messages)`}
          onClick={() => onSelectHistory(idx)}
        >
          <div className="flex items-center justify-between">
            <span className="flex-1 truncate cursor-pointer font-medium">
              {chatTitle}
            </span>
            <button
              className="ml-2 text-red-500 hover:text-red-700 opacity-70 hover:opacity-100 transition"
              onClick={e => { e.stopPropagation(); onDeleteHistory(idx); }}
              title="Delete chat"
            >
              🗑️
            </button>
          </div>
          <div className="text-xs text-gray-500 opacity-70 flex items-center justify-between">
            <span>{timestamp}</span>
            <span className="bg-blue-100 text-blue-600 px-2 py-0.5 rounded-full text-xs">
              {messageCount} msg{messageCount !== 1 ? 's' : ''}
            </span>
          </div>
        </li>
      );
    });
  }, [savedChats, onSelectHistory, onDeleteHistory]);

  return (
    <div className="w-64 p-4 flex flex-col h-screen bg-white text-black border-r border-gray-200">
      <div>
        <div className="flex items-center gap-2 justify-between">
          <div className="flex items-center gap-2">
            <img src="/juniorbot-icon.png" alt="JuniorBot" className="w-7 h-7 object-contain" />
            <span className="text-xl font-bold bg-gradient-to-r from-pink-500 to-blue-500 text-transparent bg-clip-text">
              JUNIORBOT AI
            </span>
          </div>
          <button
            className="ml-2 p-1 rounded-full hover:bg-gray-200 transition"
            style={{ width: 28, height: 28 }}
            onClick={onToggleSidebar}
            title="Close sidebar"
          >
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="#6a6a6a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="4" y1="6" x2="16" y2="6" />
              <line x1="4" y1="10" x2="16" y2="10" />
              <line x1="4" y1="14" x2="16" y2="14" />
            </svg>
        </button>
      </div>
      <div className="mt-4">
        {/* This button triggers a new chat by calling onNewChat from App */}
        <StyledWrapper>
          <button className="animated-button w-full" style={{minWidth:50}} onClick={onNewChat}>
            <svg viewBox="0 0 24 24" className="arr-2" xmlns="http://www.w3.org/2000/svg">
              <path d="M16.1716 10.9999L10.8076 5.63589L12.2218 4.22168L20 11.9999L12.2218 19.778L10.8076 18.3638L16.1716 12.9999H4V10.9999H16.1716Z" />
            </svg>
            <span className="text">NEW CHAT</span>
            <span className="circle" />
            <svg viewBox="0 0 24 24" className="arr-1" xmlns="http://www.w3.org/2000/svg">
              <path d="M16.1716 10.9999L10.8076 5.63589L12.2218 4.22168L20 11.9999L12.2218 19.778L10.8076 18.3638L16.1716 12.9999H4V10.9999H16.1716Z" />
            </svg>
          </button>
        </StyledWrapper>
        <a href="/quiz" className="mt-2 block text-center px-4 py-2 rounded-xl bg-gradient-to-r from-blue-500 to-pink-500 text-white font-semibold shadow hover:scale-105 transition">
          Quiz Generator
        </a>
      </div>
    </div>
    {/* History Tab fills the rest of the sidebar */}
    <div className="flex-1 flex flex-col mt-6 min-h-0">
      <h3 className="text-lg font-semibold mb-2" style={{ color: '#a0a0a0' }}>History</h3>
      
      <ul className="flex-1 overflow-y-auto space-y-2 pr-1">
        {chatList}
      </ul>
    </div>
  </div>
  );
});

const StyledWrapper = styled.div`
  .animated-button {
    position: relative;
    top: 10px;
    left: 30px;
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 16px 32px;
    border: 3px solid;
    border-color: transparent;
    font-size: 15px;
    background-color: inherit;
    border-radius: 100px;
    font-weight: 600;
    color: #2563eb; /* blue-600 */
    box-shadow: 0 0 0 1.5px #2563eb;
    cursor: pointer;
    overflow: hidden;
    transition: all 0.6s cubic-bezier(0.23, 1, 0.32, 1);
    width: auto;
    min-width: 0;
    margin-bottom: 8px;
    height: 36px;
  }

  .animated-button svg {
    position: absolute;
    width: 18px;
    fill: #2563eb;
    z-index: 9;
    transition: all 0.8s cubic-bezier(0.23, 1, 0.32, 1);
  }

  .animated-button .arr-1 {
    right: 10px;
  }

  .animated-button .arr-2 {
    left: -25%;
  }

  .animated-button .circle {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 14px;
    height: 14px;
    background-color: #2563eb;
    border-radius: 50%;
    opacity: 0;
    transition: all 0.8s cubic-bezier(0.23, 1, 0.32, 1);
  }

  .animated-button .text {
    position: relative;
    z-index: 1;
    transform: translateX(-8px);
    transition: all 0.8s cubic-bezier(0.23, 1, 0.32, 1);
    font-size: 15px;
    font-weight: 600;
  }

  .animated-button:hover {
    box-shadow: 0 0 0 8px transparent;
    color: #fff;
    border-radius: 12px;
    background: #2563eb;
  }

  .animated-button:hover .arr-1 {
    right: -25%;
  }

  .animated-button:hover .arr-2 {
    left: 10px;
  }

  .animated-button:hover .text {
    transform: translateX(8px);
  }

  .animated-button:hover svg {
    fill: #fff;
  }

  .animated-button:active {
    scale: 0.95;
    box-shadow: 0 0 0 2px #2563eb;
  }

  .animated-button:hover .circle {
    width: 120px;
    height: 120px;
    opacity: 1;
    background: #2563eb;
  }
`;


const Message = ({ text, isUser, isHistorical = false }) => {
  const [displayed, setDisplayed] = useState('');
  const lineRef = useRef(null);

  // typing animation - only for new messages, not historical ones
  useEffect(() => {
    if (isHistorical) {
      // For historical messages, show full text immediately
      setDisplayed(text);
    } else {
      // For new messages, use typing animation
      let pos = 0;
      setDisplayed('');
      const iv = setInterval(() => {
        pos++;
        setDisplayed(text.substring(0, pos));
        if (pos >= text.length) clearInterval(iv);
      }, 5); // Very fast typing speed (5ms instead of 10ms)
      return () => clearInterval(iv);
    }
  }, [text, isHistorical]);





  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} w-full`}
    >
      <div className={`flex items-center ${isUser ? 'flex-row-reverse' : 'flex-row'} gap-2`}>
        <motion.div
          className={`w-4 h-4 rounded-full border-2 ${isUser ? 'border-pink-500' : 'border-blue-400'}`}
          animate={{ scale: [1, 1.15, 1] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        />
        <div
          ref={lineRef}
          className={`px-4 py-2 max-w-md rounded-2xl ${
            isUser
              ? 'bg-gradient-to-r from-pink-400 to-blue-400 text-white'
              : 'bg-gray-100 text-black'
          }`}
          style={{ whiteSpace: 'pre-line' }}
        >
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
            h1: props => <h1 className="text-2xl font-bold my-2" {...props} />,
            h2: props => <h2 className="text-xl font-bold my-2" {...props} />,
            }}
          >
            {displayed}
          </ReactMarkdown>
          
        </div>
      </div>
    </motion.div>
  );
};


const App = () => {
  console.log('🔄 App component re-rendering');
  
  const [messages, setMessages] = useState([{ text: 'Hi, how can I help you today?', isUser: false, isHistorical: true }]);
  const [input, setInput] = useState('');
  const [savedChats, setSavedChats] = useState([]);
  const [showLoginPrompt, setShowLoginPrompt] = useState(false);
  const [currentUser] = useState(() => localStorage.getItem('currentUser'));
  const [relevantClips, setRelevantClips] = useState([]);
  const [relevantModel, setRelevantModel] = useState(null);
  const [show3DModel, setShow3DModel] = useState(false);
  const [showVideoPlayer, setShowVideoPlayer] = useState(false);
  const messagesEndRef = useRef(null);
  const chatContainerRef = useRef(null);
  const isGuest = !localStorage.getItem('token');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [showProfileMenu, setShowProfileMenu] = useState(false);

  // Load chat conversations on component mount
  useEffect(() => {
    loadChatConversations();
  }, []);

  // Load chat conversations from PostgreSQL
  const loadChatConversations = async () => {
    console.log('🔄 loadChatConversations called, isGuest:', isGuest);
    if (isGuest) return;
    
    try {
      const token = localStorage.getItem('token');
      console.log('🔑 Token available:', !!token, 'Token length:', token ? token.length : 0);
      const response = await fetch(`${API_BASE}/chat/history`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      console.log('📡 Chat history response status:', response.status, response.statusText);
      
      if (response.ok) {
        const history = await response.json();
        
        // Group messages into conversations based on time proximity and topic
        // Messages within 30 minutes of each other and with the same topic are grouped together
        const conversations = [];
        
        // Sort history by timestamp to ensure proper order
        const sortedHistory = history.sort((a, b) => 
          new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
        );
        
        let currentConversation = [];
        let lastTimestamp = null;
        const CONVERSATION_TIMEOUT = 30 * 60 * 1000; // 30 minutes
        
        sortedHistory.forEach((entry, index) => {
          if (entry.query && entry.response) {
            const currentTimestamp = new Date(entry.created_at).getTime();
            
            // Check if this should be part of the current conversation
            const shouldContinueConversation = lastTimestamp && 
              (currentTimestamp - lastTimestamp) < CONVERSATION_TIMEOUT &&
              entry.topic === (currentConversation[0]?.topic || entry.topic);
            
            if (shouldContinueConversation && currentConversation.length > 0) {
              // Continue current conversation
              currentConversation.push(
                {
                  text: entry.query,
                  isUser: true,
                  isHistorical: true,
                  topic: entry.topic,
                  timestamp: entry.created_at
                },
                {
                  text: entry.response,
                  isUser: false,
                  isHistorical: true,
                  topic: entry.topic,
                  timestamp: entry.created_at
                }
              );
            } else {
              // Start new conversation
              if (currentConversation.length > 0) {
                conversations.push([...currentConversation]);
              }
              
              currentConversation = [
                {
                  text: entry.query,
                  isUser: true,
                  isHistorical: true,
                  topic: entry.topic,
                  timestamp: entry.created_at
                },
                {
                  text: entry.response,
                  isUser: false,
                  isHistorical: true,
                  topic: entry.topic,
                  timestamp: entry.created_at
                }
              ];
            }
            
            lastTimestamp = currentTimestamp;
          }
        });
        
        // Add the last conversation if it exists
        if (currentConversation.length > 0) {
          conversations.push([...currentConversation]);
        }
        
        // Note: Current conversation is handled separately in the messages state
        
        console.log('📋 Processed conversations:', conversations.length, 'conversations');
        conversations.forEach((conv, idx) => {
          console.log(`  Conversation ${idx}: ${conv.length} messages, Topic: ${conv[0]?.topic || 'Unknown'}`);
        });
        
        // Show all conversations, including greeting ones
        setSavedChats(conversations);
        console.log('✅ Chat history loaded successfully:', conversations.length, 'conversations');
      } else {
        console.error('❌ Chat history request failed:', response.status, response.statusText);
      }
    } catch (error) {
      console.error('❌ Failed to load chat history:', error);
    }
  };

  // Auto-scroll to bottom when messages change
  const scrollToBottom = () => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTo({
        top: chatContainerRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  };

  useEffect(() => {
    // Small delay to ensure smooth scrolling
    const timer = setTimeout(scrollToBottom, 100);
    return () => clearTimeout(timer);
  }, [messages]);

  const handleLogout = () => {
    localStorage.removeItem('currentUser');
    localStorage.removeItem('token');
    setShowProfileMenu(false);
    window.location.reload();
  };

  // Close profile menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (showProfileMenu && !event.target.closest('.profile-menu-container')) {
        setShowProfileMenu(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [showProfileMenu]);

  const fetchWithAuth = async (path, body) => {
    const token = localStorage.getItem('token');
    const res = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify(body),
    });
    if (res.status === 401) throw new Error('unauthorized');
    if (!res.ok) throw new Error(`${path} responded ${res.status}`);
    return res.json();
  };

  const handleSend = async () => {
    if (!input.trim()) return;
    if (isGuest) { setShowLoginPrompt(true); return; }

    const query = input;
    setMessages(prev => [...prev, { text: query, isUser: true }]);
    setInput('');

    try {
      const data = await fetchWithAuth('/chat/query', { query });
      setMessages(prev => [...prev, { text: data.response || '⚠️ No response from backend.', isUser: false }]);
      setRelevantClips(Array.isArray(data.relevant_clips) ? data.relevant_clips : []);
      setRelevantModel(data.relevant_model || null);
      
      // Auto-save the chat conversation to PostgreSQL
      setTimeout(async () => {
        console.log('🔄 Reloading chat conversations after new message');
        // Simply reload the chat history to show updated conversations
        // The /chat/query endpoint already saves the individual messages
        loadChatConversations();
      }, 1000); // Wait 1 second after response to reload
      
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { text: '❌ Failed to connect to backend.', isUser: false }]);
      setRelevantClips([]);
    }
  };

  const handleNewChat = () => {
    // Start new chat (previous chat is automatically saved when user sends messages)
    setMessages([{ text: 'Hi, how can I help you today?', isUser: false, isHistorical: true }]);
    setRelevantClips([]);
    setRelevantModel(null);
    setShow3DModel(false);
    setShowVideoPlayer(false);
    
    // Force reload of chat history to ensure proper separation
    setTimeout(() => {
      loadChatConversations();
    }, 100);
  };

  const handleLoadPrevious = () => {
    if (savedChats.length) {
      const lastChat = savedChats[savedChats.length - 1];
      // Preserve all properties including timestamps when loading from history
      setMessages(lastChat.map(m => ({ ...m, isHistorical: true })));
    } else {
      alert('No previous chats available.');
    }
  };

  const handleSelectHistory = idx => {
    console.log('🎯 handleSelectHistory called with idx:', idx);
    const selectedChat = savedChats[idx];
    if (selectedChat) {
      console.log('📋 Selected chat:', selectedChat);
      console.log('📅 Chat timestamps:', selectedChat.map(m => ({ text: m.text.substring(0, 20) + '...', timestamp: m.timestamp })));
      // Preserve all properties including timestamps when loading from history
      setMessages(selectedChat.map(m => ({ ...m, isHistorical: true })));
    }
  };



  const handleDeleteHistory = async (idx) => {
    try {
      // First, immediately remove from frontend for instant feedback
      setSavedChats(chats => chats.filter((_, i) => i !== idx));
      
      // Then delete from database in the background
      const chatToDelete = savedChats[idx];
      if (!chatToDelete || chatToDelete.length === 0) return;
      
      // Find the first user message to identify the conversation
      const firstUserMessage = chatToDelete.find(msg => msg.isUser && msg.text.trim());
      if (!firstUserMessage) return;
      
      // Delete from PostgreSQL silently in background
      const token = localStorage.getItem('token');
      const url = `${API_BASE}/chat/history/conversation/delete`;
      console.log('Deleting conversation with URL:', url);
      
      fetch(url, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          query_text: firstUserMessage.text
        })
      }).then(response => {
        console.log('Delete response status:', response.status);
        if (response.ok) {
          console.log('Conversation deleted from database successfully');
        } else {
          console.error('Failed to delete conversation from database');
          // Try to get error details
          response.text().then(text => console.log('Error response:', text));
        }
      }).catch(error => {
        console.error('Error deleting conversation:', error);
      });
      
    } catch (error) {
      console.error('Error in delete function:', error);
      // If anything goes wrong, the chat is already removed from frontend
    }
  };

  return (
    <div className="flex h-screen w-screen bg-white text-black relative">
      <div className="absolute top-4 right-4 z-30 flex items-center gap-3">
        <a href="/quiz" className="px-4 py-2 rounded-full bg-gradient-to-r from-blue-500 to-pink-500 text-white font-semibold shadow hover:scale-105 transition">Quiz</a>
        {!currentUser ? (
          <div className="flex gap-3">
            <a href="/login" className="px-4 py-2 rounded-full bg-gradient-to-r from-pink-500 to-blue-500 text-white font-semibold shadow hover:scale-105 transition">Login</a>
            <a href="/signup" className="px-4 py-2 rounded-full bg-gradient-to-r from-blue-500 to-pink-500 text-white font-semibold shadow hover:scale-105 transition">Signup</a>
          </div>
        ) : (
          <div className="relative profile-menu-container">
            <button 
              className="w-10 h-10 rounded-full bg-gradient-to-r from-pink-500 to-blue-500 text-white font-bold flex items-center justify-center text-lg shadow hover:scale-105 transition"
              onClick={() => setShowProfileMenu(!showProfileMenu)}
            >
              {currentUser[0].toUpperCase()}
            </button>
            
            {showProfileMenu && (
              <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg py-1 z-50 border border-gray-200">
                <a 
                  href="/profile" 
                  className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                  onClick={() => setShowProfileMenu(false)}
                >
                  Profile
                </a>
                <button
                  onClick={handleLogout}
                  className="block w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-gray-100 transition-colors"
                >
                  Logout
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Sidebar, only render if open */}
      {sidebarOpen && (
        <Sidebar
          onNewChat={handleNewChat}
          savedChats={savedChats}
          onSelectHistory={handleSelectHistory}
          onDeleteHistory={handleDeleteHistory}
          onToggleSidebar={() => setSidebarOpen(false)}
        />
      )}
      {/* Sidebar open button, only show if sidebar is closed */}
      {!sidebarOpen && (
        <button
          className="absolute top-6 left-2 z-40 bg-white border border-gray-300 rounded-full p-1 shadow hover:bg-gray-100 transition"
          onClick={() => setSidebarOpen(true)}
          title="Open sidebar"
        >
          <svg width="24" height="24" fill="none" stroke="#2563eb" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="4" y1="6" x2="20" y2="6" />
            <line x1="4" y1="12" x2="20" y2="12" />
            <line x1="4" y1="18" x2="20" y2="18" />
          </svg>
        </button>
      )}

      <div className="flex-1 flex items-center justify-center overflow-hidden bg-cover bg-center" style={{ backgroundImage: "url('/background.png')" }}>
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6, ease: 'easeOut' }}
          className="relative w-[850px] h-[600px] flex flex-col justify-between border border-white/20 shadow-2xl bg-white/2 backdrop-blur-3xl rounded-3xl overflow-hidden"
        >
          {/* Glassy gradient overlay */}
          <div className="absolute inset-0 pointer-events-none rounded-3xl" style={{background: 'linear-gradient(135deg, rgba(255,255,255,0.01) 0%, rgba(255,255,255,0.005) 100%)'}} />
          <div className="flex-1 overflow-y-auto space-y-3 px-4 pt-5 pb-3 custom-scroll chat-container" ref={chatContainerRef}>
            {messages.map((msg, idx) => (
              <Message key={idx} text={msg.text} isUser={msg.isUser} isHistorical={msg.isHistorical} />
            ))}
            <div ref={messagesEndRef} />
          </div>

          <div className="sticky bottom-0 bg-white/60 pt-3 flex items-center space-x-2 px-4 pb-4 backdrop-blur-sm">
            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleSend()}
              placeholder="Type a message..."
              className="flex-1 p-3 rounded-xl bg-gray-100 text-black focus:outline-none"
            />
            <motion.button
              whileHover={{ scale: 1.05 }}
              onClick={handleSend}
              className="relative bg-gradient-to-r from-pink-500 to-blue-500 text-white font-semibold px-5 py-2 rounded-xl shadow-lg"
            >
              Send
            </motion.button>
          </div>

          {/* Action Buttons */}
          {(relevantClips && relevantClips.length > 0) || relevantModel ? (
            <div className="px-4 pb-3">
              <div className="flex gap-3">
                {relevantModel && (
                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    onClick={() => setShow3DModel(!show3DModel)}
                    className="bg-gradient-to-r from-purple-500 to-pink-500 text-white font-semibold px-4 py-2 rounded-lg shadow-lg"
                  >
                    {show3DModel ? 'Hide 3D Model' : 'Show 3D Model'}
                  </motion.button>
                )}
                
                {relevantClips && relevantClips.length > 0 ? (
                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    onClick={() => setShowVideoPlayer(!showVideoPlayer)}
                    className="bg-gradient-to-r from-blue-500 to-green-500 text-white font-semibold px-4 py-2 rounded-lg shadow-lg"
                  >
                    {showVideoPlayer ? 'Hide Video' : 'Show Video'}
                  </motion.button>
                ) : (
                  <div className="bg-gray-200 text-gray-600 font-semibold px-4 py-2 rounded-lg">
                    No video available
                  </div>
                )}
              </div>
            </div>
          ) : null}

          {/* 3D Model Display */}
          {show3DModel && relevantModel && (
            <div className="px-4 pb-4 mt-2">
              <div className="bg-white/80 backdrop-blur-sm rounded-lg p-3 shadow-lg border border-gray-200">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-sm font-semibold text-gray-800">
                    {relevantModel.name || relevantModel.title || '3D Model'}
                  </h3>
                  <a 
                    href={relevantModel.view_url || `https://sketchfab.com/models/${relevantModel.uid}`} 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="text-xs text-blue-600 hover:text-blue-800 underline"
                  >
                    View on Sketchfab
                  </a>
                </div>
                <div className="w-full h-[300px]">
                  <iframe
                    src={relevantModel.embed_url || `https://sketchfab.com/models/${relevantModel.uid}/embed`}
                    title="3D Model"
                    frameBorder="0"
                    allowFullScreen
                    mozallowfullscreen="true"
                    webkitallowfullscreen="true"
                    className="w-full h-full rounded"
                  />
                </div>
              </div>
            </div>
          )}

          {/* Video Player Display */}
          {showVideoPlayer && relevantClips && relevantClips.length > 0 && (
            <div className="px-4 pb-4">
              <h3 className="text-sm font-semibold text-black mb-2">Relevant Video</h3>
              {relevantClips.map((clip, i) => (
                <div key={i} className="bg-white/80 backdrop-blur-sm rounded-lg p-3 shadow-lg border border-gray-200 mb-3">
                  <div className="mb-2">
                    <h4 className="font-medium text-gray-800">{clip.title || clip.topic || 'Video Clip'}</h4>
                    <p className="text-sm text-gray-600">{clip.description || 'Relevant section'}</p>
                  </div>
                  
                  {/* YouTube Video Player */}
                  <div className="w-full h-[300px] rounded-lg overflow-hidden">
                    <iframe
                      src={`https://www.youtube.com/embed/${clip.video_id}?start=${clip.start_time || 0}&end=${clip.end_time || 0}&autoplay=0&rel=0`}
                      title={clip.title || 'Video'}
                      frameBorder="0"
                      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                      allowFullScreen
                      className="w-full h-full"
                    />
                  </div>
                  
                  {/* Video Info */}
                  <div className="mt-2 text-xs text-gray-500">
                    {typeof clip.start_time === 'number' && typeof clip.end_time === 'number' && (
                      <span>Time: {clip.start_time}s - {clip.end_time}s</span>
                    )}
                    {clip.topic && (
                      <span className="ml-2">Topic: {clip.topic}</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {showLoginPrompt && (
            <div className="absolute inset-0 flex items-center justify-center bg-black/40 backdrop-blur-sm z-40">
              <div className="bg-white/60 backdrop-blur-xl rounded-2xl p-6 w-[300px] text-center shadow-2xl border border-white/30">
                <h2 className="text-lg font-semibold mb-3 text-black">Login required</h2>
                <p className="text-sm text-black mb-4">Please log in or sign up to use the chatbot.</p>
                <div className="flex justify-center gap-3">
                  <a href="/login" className="px-4 py-2 rounded-full bg-gradient-to-r from-pink-500 to-blue-500 text-white font-semibold hover:scale-105 transition">Login</a>
                  <a href="/signup" className="px-4 py-2 rounded-full bg-gradient-to-r from-blue-500 to-pink-500 text-white font-semibold hover:scale-105 transition">Sign Up</a>
                </div>
              </div>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
};

export default App;
