/**
 * Auth service (placeholder for future authentication)
 */

export const authService = {
  getToken: () => localStorage.getItem('token') || null,
  
  setToken: (token) => localStorage.setItem('token', token),
  
  removeToken: () => localStorage.removeItem('token'),
  
  // TODO: Add login/logout when authentication is implemented
};

