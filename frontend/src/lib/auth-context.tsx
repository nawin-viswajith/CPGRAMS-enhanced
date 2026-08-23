"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api } from "./api";
import type { MeResponse } from "./types";

interface AuthState {
  me: MeResponse | null;
  loading: boolean;
  sessionExpiringSoon: boolean;
  refresh: () => Promise<void>;
  loginDemo: (persona: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

const EXPIRY_WARNING_SECONDS = 90;

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [me, setMe] = useState<MeResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [sessionExpiringSoon, setSessionExpiringSoon] = useState(false);

  const refresh = useCallback(async () => {
    try {
      const result = await api.me();
      setMe(result);
      setSessionExpiringSoon(result.session_expires_in_seconds < EXPIRY_WARNING_SECONDS);
    } catch {
      setMe(null);
      setSessionExpiringSoon(false);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const interval = setInterval(refresh, 30_000);
    return () => clearInterval(interval);
  }, [refresh]);

  const loginDemo = useCallback(async (persona: string) => {
    const result = await api.demoLogin(persona);
    setMe(result);
    setSessionExpiringSoon(false);
  }, []);

  const logout = useCallback(async () => {
    await api.logout();
    setMe(null);
  }, []);

  return (
    <AuthContext.Provider value={{ me, loading, sessionExpiringSoon, refresh, loginDemo, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
