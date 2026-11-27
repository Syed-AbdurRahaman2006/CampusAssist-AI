import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true, // Enable CORS credentials
  timeout: 30000, // 30 seconds timeout
});

// Request interceptor to add auth token to every request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('campusassist_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle authentication errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token is invalid or expired
      localStorage.removeItem('campusassist_token');
      localStorage.removeItem('campusassist_user');
      // Redirect to login if not already there
      if (!window.location.pathname.includes('/login')) {
        window.location.reload();
      }
    }
    return Promise.reject(error);
  }
);

/**
 * Send a retrieval-only message (FAQ matching)
 * @param {string} question - The user's question
 * @returns {Promise} Response from the API
 */
export const sendRetrievalMessage = async (question) => {
  try {
    const response = await api.post('/chat/retrieval', { question });
    return {
      success: true,
      data: response.data,
    };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || error.message || 'Failed to connect to server',
    };
  }
};

/**
 * Send a generative-only message (fine-tuned model)
 * @param {string} question - The user's question
 * @returns {Promise} Response from the API
 */
export const sendGenerativeMessage = async (question) => {
  try {
    const response = await api.post('/chat/generative', { question });
    return {
      success: true,
      data: response.data,
    };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || error.message || 'Failed to connect to server',
    };
  }
};

/**
 * Send a comparison message (both models)
 * @param {string} question - The user's question
 * @returns {Promise} Response from the API
 */
export const sendCompareMessage = async (question) => {
  try {
    const response = await api.post('/chat/compare', { question });
    return {
      success: true,
      data: response.data,
    };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || error.message || 'Failed to connect to server',
    };
  }
};

/**
 * Get model status
 * @returns {Promise} Model status
 */
export const getModelStatus = async () => {
  try {
    const response = await api.get('/models/status');
    return {
      success: true,
      data: response.data,
    };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || error.message || 'Failed to fetch model status',
    };
  }
};

/**
 * Get all available FAQs
 * @returns {Promise} List of FAQs
 */
export const getFAQs = async () => {
  try {
    const response = await api.get('/faqs');
    return {
      success: true,
      data: response.data,
    };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || error.message || 'Failed to fetch FAQs',
    };
  }
};

/**
 * Check API health status
 * @returns {Promise} Health status
 */
export const checkHealth = async () => {
  try {
    const response = await api.get('/health');
    return {
      success: true,
      data: response.data,
    };
  } catch (error) {
    return {
      success: false,
      error: error.message || 'Server is unreachable',
    };
  }
};

export default api;
