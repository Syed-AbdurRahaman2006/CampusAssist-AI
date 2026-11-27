import api from './api';

const TOKEN_KEY = 'campusassist_token';
const USER_KEY = 'campusassist_user';

/**
 * Register a new user and auto-login
 */
export const register = async (email, password, fullName) => {
  try {
    const response = await api.post('/auth/register', {
      email,
      password,
      full_name: fullName
    });
    
    const { access_token } = response.data;
    
    // Store token (auto-login)
    localStorage.setItem(TOKEN_KEY, access_token);
    
    // Get user info
    const userInfo = await getCurrentUser(access_token);
    if (userInfo.success) {
      localStorage.setItem(USER_KEY, JSON.stringify(userInfo.data));
    }
    
    return { success: true, token: access_token, user: userInfo.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Registration failed'
    };
  }
};

/**
 * Login user
 */
export const login = async (email, password) => {
  try {
    const response = await api.post('/auth/login', {
      email,
      password
    });
    
    const { access_token } = response.data;
    
    // Store token
    localStorage.setItem(TOKEN_KEY, access_token);
    
    // Get user info
    const userInfo = await getCurrentUser(access_token);
    if (userInfo.success) {
      localStorage.setItem(USER_KEY, JSON.stringify(userInfo.data));
    }
    
    return { success: true, token: access_token, user: userInfo.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Login failed'
    };
  }
};

/**
 * Get current user info
 */
export const getCurrentUser = async (token) => {
  try {
    const response = await api.get('/auth/me', {
      headers: {
        Authorization: `Bearer ${token || getToken()}`
      }
    });
    return { success: true, data: response.data };
  } catch (error) {
    return {
      success: false,
      error: error.response?.data?.detail || 'Failed to get user info'
    };
  }
};

/**
 * Logout user
 */
export const logout = () => {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
};

/**
 * Check if user is authenticated
 */
export const isAuthenticated = () => {
  return !!localStorage.getItem(TOKEN_KEY);
};

/**
 * Get stored token
 */
export const getToken = () => {
  return localStorage.getItem(TOKEN_KEY);
};

/**
 * Get stored user
 */
export const getUser = () => {
  const userStr = localStorage.getItem(USER_KEY);
  return userStr ? JSON.parse(userStr) : null;
};

/**
 * Set auth header for API requests
 */
export const setAuthHeader = () => {
  const token = getToken();
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
  } else {
    delete api.defaults.headers.common['Authorization'];
  }
};
