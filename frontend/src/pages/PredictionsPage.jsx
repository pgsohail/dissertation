import { useEffect, useMemo, useState } from "react"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, EmptyState, Page, Pill, Section } from "../ui/ui"

function formatWhen(iso) {
  const d = new Date(iso)
  // Cleaner, UK-style readable format
  return d.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  })
}

export function PredictionsPage() {
  const { token } = useAuth()
  const [items, setItems] = useState([])
  const [error, setError] = useState("")
  const [category, setCategory] = useState("")
  const [limit, setLimit] = useState(100)
  const [autoRefresh, setAutoRefresh] = useState(true)

  async function load() {
    const q = new URLSearchParams()
    q.set("limit", String(limit))
    if (category) q.set("category", category)
    const d = await apiFetch(`/dashboard/predictions?${q.toString()}`, { token })
    setItems(d.items || [])
  }

  useEffect(() => {
    let mounted = true
    load().catch((e) => mounted && setError(e.message))
    if (!autoRefresh) return () => {}
    const id = setInterval(() => load().catch(() => {}), 4000)
    return () => {
      mounted = false
      clearInterval(id)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token, category, limit, autoRefresh])

  const highFirst = useMemo(() => [...items].sort((a, b) => b.risk_score - a.risk_score), [items])
  const top = highFirst.slice(0, 5)

  return (
    <Page
      title="Predictions"
      subtitle="Ranked list of appointments with predicted DNA risk. Use filters to focus on one risk band."
      figure="5.3"
      actions={
        <div className="filterBar">
          <button className="btn" onClick={() => load().catch((e) => setError(e.message))}>
            Refresh now
          </button>
          <button className="btn" onClick={() => setAutoRefresh((v) => !v)}>
            Auto-refresh: {autoRefresh ? "On" : "Off"}
          </button>
        </div>
      }
    >
      {error ? <div className="error">{error}</div> : null}

      <Section
        title="Filters"
        description="Narrow the table without changing how the model scores."
        right={
          <div className="filterBar">
            <select className="selectMinimal" value={category} onChange={(e) => setCategory(e.target.value)}>
              <option value="">All risk levels</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
            <select className="selectMinimal" value={limit} onChange={(e) => setLimit(Number(e.target.value))}>
              <option value={50}>50 rows</option>
              <option value={100}>100 rows</option>
              <option value={200}>200 rows</option>
              <option value={500}>500 rows</option>
            </select>
          </div>
        }
      >
        <Card title="Highest risk (top 5)" subtitle="Quick triage — same data as the table, sorted by risk.">
          {!top.length ? (
            <EmptyState
              title="No predictions"
              description="Run Agents → Run Both, then refresh."
            />
          ) : (
            <ul style={{ margin: 0, padding: 0, listStyle: "none" }}>
              {top.map((r) => (
                <li
                  key={r.appointment_id}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 12,
                    padding: "10px 0",
                    borderBottom: "1px solid var(--border)",
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 600, color: "var(--title)", fontSize: 14 }}>
                      {formatWhen(r.appointment_datetime)}
                    </div>
                    <div style={{ fontSize: 13, color: "var(--muted)", marginTop: 2 }}>
                      {r.specialty} · {r.age_group} · lead {r.lead_time_days ?? "—"}d
                    </div>
                  </div>
                  <Pill tone={r.risk_category === "high" ? "high" : r.risk_category === "medium" ? "medium" : "low"}>
                    {r.risk_category} {Math.round(r.risk_score * 100)}%
                  </Pill>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card
          title="Reading this page"
          subtitle="For non-technical staff"
          footer="Low &lt;30%, Medium 30–60%, High ≥60% predicted probability of DNA."
        >
          <p style={{ margin: 0, fontSize: 14, color: "var(--muted)", lineHeight: 1.55 }}>
            Each row is one appointment. The model estimates how likely the patient is to miss it. High-risk rows are
            the best candidates for extra contact (e.g. phone follow-up).
          </p>
        </Card>
      </Section>

      <Section title="All rows" description="Scroll horizontally on small screens.">
        <div style={{ gridColumn: "1 / -1" }}>
          <Card title="Predictions table" subtitle={`Showing up to ${limit} rows`}>
            <div className="tableWrap">
              <table>
                <thead>
                  <tr>
                    <th>When</th>
                    <th>Specialty</th>
                    <th>Age</th>
                    <th>Gender</th>
                    <th>IMD</th>
                    <th>Lead</th>
                    <th>Risk</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((r) => (
                    <tr key={r.appointment_id}>
                      <td>{formatWhen(r.appointment_datetime)}</td>
                      <td>{r.specialty}</td>
                      <td>{r.age_group}</td>
                      <td>{r.gender}</td>
                      <td>{r.imd_quintile ?? "—"}</td>
                      <td>{r.lead_time_days ?? "—"}</td>
                      <td>
                        <Pill tone={r.risk_category === "high" ? "high" : r.risk_category === "medium" ? "medium" : "low"}>
                          {r.risk_category} {Math.round(r.risk_score * 100)}%
                        </Pill>
                      </td>
                    </tr>
                  ))}
                  {!items.length ? (
                    <tr>
                      <td colSpan={7} style={{ color: "var(--muted)", whiteSpace: "normal", padding: "20px 10px" }}>
                        No predictions yet. Use Agents → Run Prediction (after training a model).
                      </td>
                    </tr>
                  ) : null}
                </tbody>
              </table>
            </div>
          </Card>
        </div>
      </Section>
    </Page>
  )
}
