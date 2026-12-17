import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 15000,
});

export function getApiErrorMessage(err: any, fallback = 'Something went wrong. Please try again.'): string {
  if (!err?.response) {
    return 'Cannot reach the Farm2Market backend server. Please ensure the Django server is running on http://127.0.0.1:8025.';
  }
  const data = err.response.data;
  if (data?.error?.message) return String(data.error.message);
  if (data?.detail) return String(data.detail);
  if (typeof data === 'object' && data !== null) {
    const firstKey = Object.keys(data)[0];
    if (firstKey) {
      const val = data[firstKey];
      if (Array.isArray(val) && val.length > 0) return String(val[0]);
      if (typeof val === 'string') return val;
    }
  }
  if (err.response.status >= 500) {
    return 'Server error occurred while processing your request. Please try again.';
  }
  return fallback;
}

api.interceptors.request.use((config) => {
  const access = localStorage.getItem('f2m_access_token');
  if (access && config.headers) {
    config.headers.Authorization = `Bearer ${access}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const isAuthEndpoint =
      original?.url?.includes('/auth/login/') ||
      original?.url?.includes('/auth/register/') ||
      original?.url?.includes('/auth/refresh/');

    if (error.response?.status === 401 && !original?._retry && !isAuthEndpoint) {
      original._retry = true;
      const refresh = localStorage.getItem('f2m_refresh_token');
      if (refresh) {
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/refresh/`, { refresh });
          const newAccess = res.data.access;
          localStorage.setItem('f2m_access_token', newAccess);
          if (res.data.refresh) {
            localStorage.setItem('f2m_refresh_token', res.data.refresh);
          }
          original.headers.Authorization = `Bearer ${newAccess}`;
          return api(original);
        } catch {
          localStorage.removeItem('f2m_access_token');
          localStorage.removeItem('f2m_refresh_token');
          localStorage.removeItem('f2m_user');
        }
      }
    }
    return Promise.reject(error);
  }
);
