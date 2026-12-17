import { create } from 'zustand';
import { api } from '../services/api';
import type { User } from '../types';

interface AuthState {
  user: User | null;
  accessToken: string | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (payload: {
    email: string;
    password: string;
    full_name: string;
    phone?: string;
    role_code: string;
    state?: string;
    city?: string;
  }) => Promise<User>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  hasRole: (roleCode: string) => boolean;
  hasPermission: (permCode: string) => boolean;
}

const storedUser = localStorage.getItem('f2m_user');

export const useAuthStore = create<AuthState>((set, get) => ({
  user: storedUser ? (JSON.parse(storedUser) as User) : null,
  accessToken: localStorage.getItem('f2m_access_token'),
  isLoading: false,

  login: async (email, password) => {
    set({ isLoading: true });
    try {
      const res = await api.post('/auth/login/', { email, password });
      const { user, access, refresh } = res.data;
      localStorage.setItem('f2m_access_token', access);
      localStorage.setItem('f2m_refresh_token', refresh);
      localStorage.setItem('f2m_user', JSON.stringify(user));
      set({ user, accessToken: access, isLoading: false });
      return user;
    } catch (err) {
      set({ isLoading: false });
      throw err;
    }
  },

  register: async (payload) => {
    set({ isLoading: true });
    try {
      const res = await api.post('/auth/register/', payload);
      const { user, access, refresh } = res.data;
      localStorage.setItem('f2m_access_token', access);
      localStorage.setItem('f2m_refresh_token', refresh);
      localStorage.setItem('f2m_user', JSON.stringify(user));
      set({ user, accessToken: access, isLoading: false });
      return user;
    } catch (err) {
      set({ isLoading: false });
      throw err;
    }
  },

  logout: async () => {
    const refresh = localStorage.getItem('f2m_refresh_token');
    try {
      if (refresh) {
        await api.post('/auth/logout/', { refresh });
      }
    } catch {
      // ignore logout network errors
    }
    localStorage.removeItem('f2m_access_token');
    localStorage.removeItem('f2m_refresh_token');
    localStorage.removeItem('f2m_user');
    set({ user: null, accessToken: null });
  },

  refreshUser: async () => {
    const token = localStorage.getItem('f2m_access_token');
    if (!token) return;
    try {
      const res = await api.get('/auth/me/');
      localStorage.setItem('f2m_user', JSON.stringify(res.data));
      set({ user: res.data });
    } catch {
      // ignore
    }
  },

  hasRole: (roleCode) => {
    const u = get().user;
    return !!u && u.roles.includes(roleCode);
  },

  hasPermission: (permCode) => {
    const u = get().user;
    if (!u) return false;
    if (u.roles.includes('SUPER_ADMIN')) return true;
    return u.permissions.includes(permCode);
  },
}));
