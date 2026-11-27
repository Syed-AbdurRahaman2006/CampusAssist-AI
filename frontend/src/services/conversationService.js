import api from './api';

/**
 * Get all conversations for current user
 * Relies on axios default headers set by setAuthHeader()
 */
export const getConversations = async () => {
  try {
    const response = await api.get('/conversations');
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Failed to fetch conversations'
    };
  }
};

/**
 * Get a specific conversation with messages
 * Relies on axios default headers set by setAuthHeader()
 */
export const getConversation = async (conversationId) => {
  try {
    const response = await api.get(`/conversations/${conversationId}`);
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Failed to fetch conversation'
    };
  }
};

/**
 * Create a new conversation
 * Relies on axios default headers set by setAuthHeader()
 */
export const createConversation = async (title, mode) => {
  try {
    const response = await api.post('/conversations', { title, mode });
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Failed to create conversation'
    };
  }
};

/**
 * Send a message in a conversation
 * Relies on axios default headers set by setAuthHeader()
 */
export const sendMessage = async (conversationId, question, mode) => {
  try {
    const response = await api.post(
      `/conversations/${conversationId}/messages`,
      { question, mode }
    );
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Failed to send message'
    };
  }
};

/**
 * Delete a conversation
 * Relies on axios default headers set by setAuthHeader()
 */
export const deleteConversation = async (conversationId) => {
  try {
    await api.delete(`/conversations/${conversationId}`);
    return { success: true };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Failed to delete conversation'
    };
  }
};
