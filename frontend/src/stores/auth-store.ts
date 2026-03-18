import { create } from "zustand";

interface AuthState {
  token: string | null;
  username: string | null;
  role: string | null;
  isAuthenticated: boolean;
  login: (token: string, username: string, role: string) => void;
  logout: () => void;
}

/**
 * Auth store — ADR-003 (Zustand).
 * Accessible outside React (e.g. from Axios interceptors, WebSocket handlers).
 */
export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem("access_token"),
  username: localStorage.getItem("username"),
  role: localStorage.getItem("role"),
  isAuthenticated: !!localStorage.getItem("access_token"),

  login: (token, username, role) => {
    localStorage.setItem("access_token", token);
    localStorage.setItem("username", username);
    localStorage.setItem("role", role);
    set({ token, username, role, isAuthenticated: true });
  },

  logout: () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("username");
    localStorage.removeItem("role");
    set({ token: null, username: null, role: null, isAuthenticated: false });
  },
}));
