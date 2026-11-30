import { useState, useEffect } from 'react';
import { Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import Chat from './components/Chat';
import Sidebar from './components/Sidebar';
import Login from './pages/Login';
import Landing from './pages/Landing';
import { checkHealth, getModelStatus } from './services/api';
import { isAuthenticated, getUser, logout, setAuthHeader } from './services/authService';
import { getConversations, getConversation, deleteConversation } from './services/conversationService';

function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [serverStatus, setServerStatus] = useState('checking');
  const [modelStatus, setModelStatus] = useState(null);
  const [chatKey, setChatKey] = useState(0);
  const [selectedMode, setSelectedMode] = useState('retrieval');
  const [user, setUser] = useState(null);
  const [isAuthChecked, setIsAuthChecked] = useState(false);
  const [conversations, setConversations] = useState([]);
  const [currentConversation, setCurrentConversation] = useState(null);

  // Fetch conversations from MongoDB
  const fetchConversations = async () => {
    const result = await getConversations();
    if (result.success) {
      setConversations(result.data);
    }
  };

  useEffect(() => {
    // Check authentication status
    if (isAuthenticated()) {
      const storedUser = getUser();
      setUser(storedUser);
      setAuthHeader();
    }
    setIsAuthChecked(true);

    // Check server health and model status
    const checkStatus = async () => {
      const healthResult = await checkHealth();
      setServerStatus(healthResult.success ? 'online' : 'offline');
      
      if (healthResult.success) {
        const modelResult = await getModelStatus();
        if (modelResult.success) {
          setModelStatus(modelResult.data);
        }
      }
    };

    checkStatus();
    const statusInterval = setInterval(checkStatus, 30000);

    // Fetch conversations if authenticated
    if (isAuthenticated()) {
      fetchConversations();
    }

    // Check if screen is mobile
    const handleResize = () => {
      if (window.innerWidth < 768) {
        setIsSidebarOpen(false);
      }
    };

    handleResize();
    window.addEventListener('resize', handleResize);
    return () => {
      window.removeEventListener('resize', handleResize);
      clearInterval(statusInterval);
    };
  }, []);

  // Keep the UI in retrieval-only mode when generative AI is unavailable.
  useEffect(() => {
    if (modelStatus?.generative_available === false && selectedMode !== 'retrieval') {
      setSelectedMode('retrieval');
    }
  }, [modelStatus, selectedMode]);

  const handleNewChat = () => {
    setCurrentConversation(null);
    setChatKey((prev) => prev + 1);
  };

  const handleConversationClick = async (conversationId) => {
    const result = await getConversation(conversationId);
    if (result.success) {
      setCurrentConversation(result.data);
      setSelectedMode(result.data.mode || 'retrieval');
    }
    // Close sidebar on mobile after selecting conversation
    if (window.innerWidth < 768) {
      setIsSidebarOpen(false);
    }
  };

  const handleConversationCreated = (newConversation) => {
    setConversations((prev) => [newConversation, ...prev]);
    setCurrentConversation(newConversation);
  };

  const handleDeleteConversation = async (conversationId) => {
    const result = await deleteConversation(conversationId);
    if (result.success) {
      setConversations((prev) => prev.filter((c) => c.id !== conversationId));
      if (currentConversation?.id === conversationId) {
        setCurrentConversation(null);
        setChatKey((prev) => prev + 1);
      }
    }
  };

  const toggleSidebar = () => {
    setIsSidebarOpen(!isSidebarOpen);
  };

  const handleLoginSuccess = (userData) => {
    setUser(userData);
    setAuthHeader();
    fetchConversations(); // Fetch conversations after login
    navigate('/chat'); // Navigate to chat after login
  };

  const handleLogout = () => {
    logout();
    setUser(null);
    setConversations([]);
    setCurrentConversation(null);
    setChatKey((prev) => prev + 1); // Clear current chat
    navigate('/'); // Navigate to landing page after logout
  };

  // Show loading while checking auth
  if (!isAuthChecked) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/" element={user ? <Navigate to="/chat" /> : <Landing />} />
      <Route path="/login" element={user ? <Navigate to="/chat" /> : <Login onLoginSuccess={handleLoginSuccess} />} />
      
      {/* Protected Routes */}
      <Route 
        path="/chat" 
        element={
          user ? (
            <div className="flex h-screen bg-gradient-to-br from-gray-50 to-gray-100 overflow-hidden">
              {/* Sidebar */}
              <Sidebar
                isOpen={isSidebarOpen}
                onNewChat={handleNewChat}
                onClose={() => setIsSidebarOpen(false)}
                conversations={conversations}
                currentConversation={currentConversation}
                onConversationClick={handleConversationClick}
                onDeleteConversation={handleDeleteConversation}
              />

              {/* Main Chat Area */}
              <div className="flex-1 flex flex-col min-w-0">
                {/* Header - Fixed at top, always visible */}
                <div className="flex-shrink-0 bg-white shadow-md px-4 md:px-6 py-3 md:py-4 flex items-center justify-between z-10">
                  <div className="flex items-center gap-3 md:gap-4 min-w-0">
                    {/* Mobile menu button */}
                    <button
                      onClick={toggleSidebar}
                      className="md:hidden p-2 rounded-lg hover:bg-blue-50 transition-colors flex-shrink-0"
                      aria-label="Toggle sidebar"
                    >
                      <svg className="w-6 h-6 text-gray-700" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                      </svg>
                    </button>

                    {/* Logo and Title */}
                    <div className="flex items-center gap-3 min-w-0">
                      <div className="flex-shrink-0 w-10 h-10 md:w-12 md:h-12 bg-gradient-to-br from-blue-600 to-indigo-700 rounded-xl flex items-center justify-center shadow-lg">
                        <svg className="w-6 h-6 md:w-7 md:h-7 text-white" fill="currentColor" viewBox="0 0 20 20">
                          <path d="M10.394 2.08a1 1 0 00-.788 0l-7 3a1 1 0 000 1.84L5.25 8.051a.999.999 0 01.356-.257l4-1.714a1 1 0 11.788 1.838L7.667 9.088l1.94.831a1 1 0 00.787 0l7-3a1 1 0 000-1.838l-7-3zM3.31 9.397L5 10.12v4.102a8.969 8.969 0 00-1.05-.174 1 1 0 01-.89-.89 11.115 11.115 0 01.25-3.762zM9.3 16.573A9.026 9.026 0 007 14.935v-3.957l1.818.78a3 3 0 002.364 0l5.508-2.361a11.026 11.026 0 01.25 3.762 1 1 0 01-.89.89 8.968 8.968 0 00-5.35 2.524 1 1 0 01-1.4 0zM6 18a1 1 0 001-1v-2.065a8.935 8.935 0 00-2-.712V17a1 1 0 001 1z"/>
                        </svg>
                      </div>
                      <div className="min-w-0">
                        <h1 className="text-lg md:text-2xl font-bold text-gray-800 truncate">CampusAssist AI</h1>
                        <p className="text-xs md:text-sm text-gray-500 hidden sm:block">Your AI-Powered Campus Helpdesk</p>
                      </div>
                    </div>
                  </div>

                  {/* Status and User Info */}
                  <div className="flex items-center gap-2 md:gap-3 flex-shrink-0">
                    {/* Server Status - Hidden on small mobile */}
                    <div className="hidden sm:flex items-center gap-2 px-2 md:px-3 py-1.5 bg-green-50 rounded-lg border border-green-200">
                      <div className={`w-2 h-2 rounded-full ${
                        serverStatus === 'online' ? 'bg-green-500 animate-pulse' : 'bg-red-500'
                      }`} />
                      <span className="text-xs md:text-sm font-medium text-green-700">
                        {serverStatus === 'online' ? 'Online' : 'Offline'}
                      </span>
                    </div>
                    
                    {/* Model Status - Hidden on mobile */}
                    {modelStatus && modelStatus.generative_model_loaded && (
                      <div className="hidden lg:flex items-center gap-2 px-3 py-1.5 bg-blue-50 rounded-lg border border-blue-200">
                        <svg className="w-4 h-4 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                          <path d="M13 7H7v6h6V7z"/>
                          <path fillRule="evenodd" d="M7 2a1 1 0 012 0v1h2V2a1 1 0 112 0v1h2a2 2 0 012 2v2h1a1 1 0 110 2h-1v2h1a1 1 0 110 2h-1v2a2 2 0 01-2 2h-2v1a1 1 0 11-2 0v-1H9v1a1 1 0 11-2 0v-1H5a2 2 0 01-2-2v-2H2a1 1 0 110-2h1V9H2a1 1 0 010-2h1V5a2 2 0 012-2h2V2zM5 5h10v10H5V5z" clipRule="evenodd" />
                        </svg>
                        <span className="text-sm font-medium text-blue-700">AI Ready</span>
                      </div>
                    )}

                    {/* User Menu */}
                    <div className="flex items-center gap-2 md:gap-3 pl-2 md:pl-3 border-l border-gray-300">
                      <div className="hidden md:block text-right">
                        <p className="text-sm font-medium text-gray-700 truncate max-w-[150px]">{user?.email}</p>
                        <p className="text-xs text-gray-500">Logged in</p>
                      </div>
                      <button
                        onClick={handleLogout}
                        className="p-2 text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all duration-200 flex-shrink-0"
                        title="Logout"
                        aria-label="Logout"
                      >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                        </svg>
                      </button>
                    </div>
                  </div>
                </div>

                {/* Chat Component - Fills remaining space */}
                <Chat 
                  key={chatKey} 
                  serverStatus={serverStatus}
                  modelStatus={modelStatus}
                  selectedMode={selectedMode}
                  onModeChange={setSelectedMode}
                  currentConversation={currentConversation}
                  onConversationCreated={handleConversationCreated}
                />
              </div>
            </div>
          ) : (
            <Navigate to="/login" />
          )
        } 
      />

      {/* Catch all - redirect to home */}
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}

export default App;
