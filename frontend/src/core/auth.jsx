import { createContext, useContext, useEffect, useMemo, useState } from "react"
import { apiFetch } from "./api"

const AuthCtx = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem("token") || "")
  const [role, setRole] = useState(localStorage.getItem("role") || "")
  const [username, setUsername] = useState(localStorage.getItem("username") || "")
  const [checked, setChecked] = useState(false)

  async function login(username, password) {
    const data = await apiFetch("/auth/login", { body: { username, password } })
    setToken(data.access_token)
    setRole(data.role)
    setUsername(data.username)
    localStorage.setItem("token", data.access_token)
    localStorage.setItem("role", data.role)
    localStorage.setItem("username", data.username)
    return data
  }

  function logout() {
    setToken("")
    setRole("")
    setUsername("")
    localStorage.removeItem("token")
    localStorage.removeItem("role")
    localStorage.removeItem("username")
  }

  // Validate saved session on startup; if backend rejects it, force re-login.
  useEffect(() => {
    let mounted = true
    async function check() {
      if (!token) {
        if (mounted) setChecked(true)
        return
      }
      try {
        const me = await apiFetch("/auth/me", { token })
        if (!mounted) return
        setRole(me.role)
        setUsername(me.username)
        localStorage.setItem("role", me.role)
        localStorage.setItem("username", me.username)
      } catch (e) {
        if (!mounted) return
        if (e?.status === 401) logout()
      } finally {
        if (mounted) setChecked(true)
      }
    }
    check()
    return () => {
      mounted = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const value = useMemo(
    () => ({ token, role, username, login, logout, checked }),
    [token, role, username, checked]
  )

  return <AuthCtx.Provider value={value}>{children}</AuthCtx.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthCtx)
  if (!ctx) throw new Error("AuthProvider missing")
  return ctx
}

