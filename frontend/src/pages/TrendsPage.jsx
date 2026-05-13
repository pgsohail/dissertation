import { useEffect, useMemo, useState } from "react"
import { Line, Bar } from "react-chartjs-2"
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
  BarElement,
} from "chart.js"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, EmptyState, Page, Section } from "../ui/ui"

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, BarElement)

export function TrendsPage() {
  const { token } = useAuth()
  const [weekSeries, setWeekSeries] = useState([])
  const [dowSeries, setDowSeries] = useState([])
  const [specSeries, setSpecSeries] = useState([])
  const [ageSeries, setAgeSeries] = useState([])
  const [error, setError] = useState("")
  const [autoRefresh, setAutoRefresh] = useState(true)
  const [lastUpdated, setLastUpdated] = useState(null)

  async function load() {
    const [w, d, s, a] = await Promise.all([
      apiFetch("/dashboard/trends/dna-rate?group_by=week", { token }),
      apiFetch("/dashboard/trends/dna-rate?group_by=day_of_week", { token }),
      apiFetch("/dashboard/trends/dna-rate?group_by=specialty", { token }),
      apiFetch("/dashboard/trends/dna-rate?group_by=age_group", { token }),
    ])
    setWeekSeries(w.series || [])
    setDowSeries(d.series || [])
    setSpecSeries(s.series || [])
    setAgeSeries(a.series || [])
    setLastUpdated(new Date())
  }

  useEffect(() => {
    let mounted = true
    load().catch((e) => mounted && setError(e.message))
    if (!autoRefresh) return () => {}
    const id = setInterval(() => {
      load().catch(() => {})
    }, 4000)
    return () => {
      mounted = false
      clearInterval(id)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token, autoRefresh])

  const weekChart = useMemo(
    () => ({
      labels: weekSeries.map((x) => x.key),
      datasets: [
        {
          label: "DNA rate",
          data: weekSeries.map((x) => Math.round(x.dna_rate * 1000) / 10),
          borderColor: "rgba(43,201,255,0.9)",
          backgroundColor: "rgba(43,201,255,0.25)",
          tension: 0.3,
        },
      ],
    }),
    [weekSeries]
  )

  const dowLabels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
  const dowChart = useMemo(
    () => ({
      labels: dowSeries.map((x) => dowLabels[x.key] || String(x.key)),
      datasets: [
        {
          label: "DNA rate (%)",
          data: dowSeries.map((x) => Math.round(x.dna_rate * 1000) / 10),
          backgroundColor: "rgba(255,208,80,0.25)",
          borderColor: "rgba(255,208,80,0.8)",
          borderWidth: 1,
        },
      ],
    }),
    [dowSeries]
  )

  const specChart = useMemo(
    () => ({
      labels: specSeries.map((x) => x.key),
      datasets: [
        {
          label: "DNA rate (%)",
          data: specSeries.map((x) => Math.round(x.dna_rate * 1000) / 10),
          backgroundColor: "rgba(123,92,255,0.16)",
          borderColor: "rgba(123,92,255,0.45)",
          borderWidth: 1,
        },
      ],
    }),
    [specSeries]
  )

  const ageChart = useMemo(
    () => ({
      labels: ageSeries.map((x) => x.key),
      datasets: [
        {
          label: "DNA rate (%)",
          data: ageSeries.map((x) => Math.round(x.dna_rate * 1000) / 10),
          backgroundColor: "rgba(43,201,255,0.12)",
          borderColor: "rgba(43,201,255,0.35)",
          borderWidth: 1,
        },
      ],
    }),
    [ageSeries]
  )

  return (
    <Page
      title="Trends"
      subtitle="Charts update automatically when the database changes (e.g., after running agents)."
      figure="5.4"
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

      <Section title="Over time" description="Weekly DNA rate (historical) — useful to monitor improvements.">
        <Card title="DNA rate over time (weekly)" subtitle="Lower is better">
          <div style={{ height: 260 }}>
            <Line
              data={weekChart}
              options={{
                maintainAspectRatio: false,
                scales: { y: { ticks: { callback: (v) => `${v}%` } } },
                plugins: { legend: { display: false } },
              }}
            />
          </div>
        </Card>
        <Card
          title="How to use this chart"
          subtitle="Plain-language guidance"
          footer={lastUpdated ? `Last updated: ${lastUpdated.toLocaleString()}` : "Loading…"}
        >
          <div style={{ color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            This chart is calculated from historical attended vs DNA outcomes stored in the database. In a real rollout,
            you would compare “before vs after” the reminder policy. Use Simulations to estimate impact.
          </div>
        </Card>
      </Section>

      <Section title="Where DNAs happen more" description="Breakdowns to identify higher-risk patterns.">
        <Card title="By day of week" subtitle="Known DNA pattern: Monday often higher">
          <div style={{ height: 240 }}>
            <Bar data={dowChart} options={{ maintainAspectRatio: false, plugins: { legend: { display: false } } }} />
          </div>
        </Card>
        <Card title="By specialty (top 20)" subtitle="Helps focus operational effort on the biggest contributors">
          <div style={{ height: 240 }}>
            <Bar data={specChart} options={{ maintainAspectRatio: false, plugins: { legend: { display: false } } }} />
          </div>
        </Card>
        <Card title="By age group" subtitle="Useful for equity checks and targeted comms">
          <div style={{ height: 240 }}>
            <Bar data={ageChart} options={{ maintainAspectRatio: false, plugins: { legend: { display: false } } }} />
          </div>
        </Card>
        <Card
          title="What to do next"
          subtitle="Operational actions"
          footer="High-risk appointments are in Predictions → sort by risk."
        >
          <ul style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            <li>Use the Risk page to see how many are high-risk right now.</li>
            <li>Use Predictions to prioritise phone call follow-ups for high-risk.</li>
            <li>Monitor these trends weekly to see whether the intervention is working.</li>
          </ul>
        </Card>
      </Section>

      {!weekSeries.length && !dowSeries.length ? (
        <Section title="No data yet" description="Load dataset and train the model to populate trends.">
          <div style={{ gridColumn: "1 / -1" }}>
            <EmptyState
              title="Trends are empty"
              description="Run the pipeline (build dataset → train → run agents). Then reload this page."
            />
          </div>
        </Section>
      ) : null}
    </Page>
  )
}

