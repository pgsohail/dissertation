import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { useAuth } from "../core/auth"
import { Card, Page, Section } from "../ui/ui"
import "./login.css"

export function LoginPage() {
  const { login } = useAuth()
  const nav = useNavigate()
  const [username, setUsername] = useState("admin")
  const [password, setPassword] = useState("admin123")
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  async function onSubmit(e) {
    e.preventDefault()
    setLoading(true)
    setError("")
    try {
      await login(username, password)
      nav("/")
    } catch (err) {
      setError(err.message || "Login failed")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="loginShell">
      <div className="loginWrap">
        <Page title="Sign in" subtitle="Local dashboard login. If you restarted the backend, sign in again.">
          <Section title="Account" description="Local users for role-based views.">
            <div style={{ gridColumn: "1 / -1" }}>
              <Card
                title="Welcome back"
                subtitle="Enter your username and password."
                footer={
                  <div className="loginHints">
                    <span><b>admin</b> / admin123</span>
                    <span>·</span>
                    <span><b>scheduler</b> / scheduler123</span>
                    <span>·</span>
                    <span><b>analyst</b> / analyst123</span>
                  </div>
                }
              >
                <form onSubmit={onSubmit} className="loginForm">
                  <label className="field">
                    <div className="fieldLabel">Username</div>
                    <input className="fieldInput" value={username} onChange={(e) => setUsername(e.target.value)} />
                  </label>
                  <label className="field">
                    <div className="fieldLabel">Password</div>
                    <div className="fieldRow">
                      <input
                        className="fieldInput"
                        type={showPassword ? "text" : "password"}
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                      />
                      <button type="button" className="btn" onClick={() => setShowPassword((v) => !v)}>
                        {showPassword ? "Hide" : "Show"}
                      </button>
                    </div>
                  </label>

                  {error ? <div className="loginError">{error}</div> : null}

                  <button className="btnPrimary" disabled={loading}>
                    {loading ? "Signing in..." : "Sign in"}
                  </button>
                </form>
              </Card>
            </div>
          </Section>
        </Page>
      </div>
    </div>
  )
}

