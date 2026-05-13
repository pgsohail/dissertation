/**
 * Top-level routes: AuthProvider wraps the tree; ProtectedRoute enforces JWT + optional role list.
 * Dashboard pages under Layout map to backend /api/dashboard/*; Agents uses /api/admin/agents/*.
 */
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom"
import "./App.css"
import { AuthProvider, useAuth } from "./core/auth"
import { Layout } from "./core/layout/Layout"
import { FigurePrefsProvider } from "./ui/ui"
import { LoginPage } from "./pages/LoginPage"
import { HomePage } from "./pages/HomePage"
import { RiskOverviewPage } from "./pages/RiskOverviewPage"
import { PredictionsPage } from "./pages/PredictionsPage"
import { TrendsPage } from "./pages/TrendsPage"
import { ModelPerformancePage } from "./pages/ModelPerformancePage"
import { SimulationsPage } from "./pages/SimulationsPage"
import { AgentsPage } from "./pages/AgentsPage"
import { RemindersPage } from "./pages/RemindersPage"

function ProtectedRoute({ children, roles }) {
  const { token, role, checked } = useAuth()
  if (!checked) {
    return (
      <div style={{ padding: 24, fontFamily: "system-ui", color: "#374151" }}>
        Loading session…
      </div>
    )
  }
  if (!token) return <Navigate to="/login" replace />
  if (roles?.length && !roles.includes(role)) return <Navigate to="/" replace />
  return children
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route index element={<HomePage />} />
        <Route path="risk" element={<RiskOverviewPage />} />
        <Route path="predictions" element={<PredictionsPage />} />
        <Route path="trends" element={<TrendsPage />} />
        <Route path="model" element={<ModelPerformancePage />} />
        <Route path="agents" element={<AgentsPage />} />
        <Route
          path="reminders"
          element={
            <ProtectedRoute roles={["admin", "scheduler"]}>
              <RemindersPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="simulations"
          element={
            <ProtectedRoute roles={["admin", "analyst"]}>
              <SimulationsPage />
            </ProtectedRoute>
          }
        />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <AuthProvider>
      {/* Login + dashboard both use <Page>, which needs useFigurePrefs — provider must wrap all routes. */}
      <FigurePrefsProvider>
        <BrowserRouter>
          <AppRoutes />
        </BrowserRouter>
      </FigurePrefsProvider>
    </AuthProvider>
  )
}
