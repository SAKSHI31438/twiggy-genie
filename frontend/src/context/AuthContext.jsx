import { createContext, useContext, useState } from "react";
import { authAPI } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() =>
    localStorage.getItem("twiggy_token"),
  );

  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem("twiggy_user");
    return saved ? JSON.parse(saved) : null;
  });

  const updateUser = (updatedUser) => {
    setUser((previousUser) => {
      const nextUser = {
        ...(previousUser || {}),
        ...updatedUser,
      };

      localStorage.setItem("twiggy_user", JSON.stringify(nextUser));
      return nextUser;
    });
  };

  const saveSession = (data) => {
    const accessToken = data.access_token;

    if (!accessToken) {
      throw new Error("Backend did not return an access token.");
    }

    localStorage.setItem("twiggy_token", accessToken);
    setToken(accessToken);

    const profile = data.user || data.profile || null;

    if (profile) {
      localStorage.setItem("twiggy_user", JSON.stringify(profile));
      setUser(profile);
    }
  };

  const login = async (email, password) => {
    const data = await authAPI.login({ email, password });
    saveSession(data);
  };

  const signup = async (payload) => {
    const data = await authAPI.signup(payload);
    saveSession(data);
  };

  const logout = () => {
    localStorage.removeItem("twiggy_token");
    localStorage.removeItem("twiggy_user");
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ token, user, login, signup, logout, updateUser }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
