import { apiRequest } from './apiClient';

export interface User {
  id: string;
  name: string;
  email: string;
  avatar_url?: string | null;
  streak_days: number;
  longest_streak?: number;
  xp: number;
  level_title: string;
  rank_level?: number;
  next_rank_xp?: number;
  rank_progress_percentage?: number;
  last_active?: string | null;
}

export interface AuthResponse {
  token: string;
  user: User;
}

const TOKEN_KEY = 'sqlforge_token';
const USER_KEY = 'sqlforge_user';

export const authService = {
  async login(email: string, password: string): Promise<AuthResponse> {
    const res = await apiRequest<AuthResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    localStorage.setItem(TOKEN_KEY, res.token);
    localStorage.setItem(USER_KEY, JSON.stringify(res.user));
    return res;
  },

  async signup(name: string, email: string, password: string): Promise<AuthResponse> {
    const res = await apiRequest<AuthResponse>('/auth/signup', {
      method: 'POST',
      body: JSON.stringify({ name, email, password }),
    });
    localStorage.setItem(TOKEN_KEY, res.token);
    localStorage.setItem(USER_KEY, JSON.stringify(res.user));
    return res;
  },

  async logout(): Promise<void> {
    try {
      await apiRequest('/auth/logout', { method: 'POST' });
    } catch {
      // ignore
    }
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },

  async getCurrentUser(): Promise<User | null> {
    const token = localStorage.getItem(TOKEN_KEY);
    if (!token) return null;
    try {
      const user = await apiRequest<User>('/auth/me');
      localStorage.setItem(USER_KEY, JSON.stringify(user));
      return user;
    } catch {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(USER_KEY);
      return null;
    }
  },

  async updateProfile(payload: { name?: string; email?: string; current_password?: string; new_password?: string }): Promise<User> {
    const user = await apiRequest<User>('/auth/me', {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
    localStorage.setItem(USER_KEY, JSON.stringify(user));
    return user;
  },

  getCachedUser(): User | null {
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) return null;
    try { return JSON.parse(raw) as User; } catch { return null; }
  },
};

