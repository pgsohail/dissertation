import { useEffect, useMemo, useState } from "react"
import { Doughnut, Bar } from "react-chartjs-2"
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
} from "chart.js"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, Kpi, Page, Pill, Section } from "../ui/ui"

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement)

export function RiskOverviewPage() {
  const { token } = useAuth()
  const [summary, setSummary] = useState(null)
  const [error, setError] = useState("")

  useEffect(() => {
    let mounted = true
    apiFetch("/dashboard/summary", { token })
      .then((d) => mounted && setSummary(d))
      .catch((e) => mounted && setError(e.message))
    return () => {
      mounted = false
    }
  }, [token])

  const counts = summary?.risk_category_counts || { low: 0, medium: 0, high: 0 }
  const total = (counts.low || 0) + (counts.medium || 0) + (counts.high || 0)
  const pct = (n) => (total ? Math.round((n / total) * 100) : 0)

  const doughnut = useMemo(
    () => ({
      labels: ["Low", "Medium", "High"],
      datasets: [
        {
          data: [counts.low || 0, counts.medium || 0, counts.high || 0],
          backgroundColor: ["rgba(43,201,255,0.35)", "rgba(255,208,80,0.35)", "rgba(255,90,90,0.35)"],
          borderColor: ["rgba(43,201,255,0.8)", "rgba(255,208,80,0.8)", "rgba(255,90,90,0.8)"],
          borderWidth: 1,
        },
      ],
    }),
    [counts]
  )

  const bar = useMemo(
    () => ({
      labels: ["Low", "Medium", "High"],
      datasets: [
        {
          label: "Appointments",
          data: [counts.low || 0, counts.medium || 0, counts.high || 0],
          backgroundColor: ["rgba(43,201,255,0.25)", "rgba(255,208,80,0.25)", "rgba(255,90,90,0.25)"],
          borderColor: ["rgba(43,201,255,0.8)", "rgba(255,208,80,0.8)", "rgba(255,90,90,0.8)"],
          borderWidth: 1,
        },
      ],
    }),
    [counts]
  )

  return (
    <Page
      title="Risk"
      subtitle="This page answers: How many appointments are high risk, and what actions should staff take next?"
      figure="5.2"
    >
      {error ? <div className="error">{error}</div> : null}

      <Section title="At a glance" description="Simple counts and percentages for normal users.">
        <Card>
          <Kpi label="Appointments scored" value={summary?.appointments_scored ?? "—"} hint="If this is low, run the agents." />
        </Card>
        <Card>
          <Kpi label="High risk" value={`${counts.high || 0} (${pct(counts.high || 0)}%)`} hint="High = ≥60% predicted DNA." />
        </Card>
        <Card>
          <Kpi label="Medium risk" value={`${counts.medium || 0} (${pct(counts.medium || 0)}%)`} hint="Medium = 30–60% predicted DNA." />
        </Card>
        <Card>
          <Kpi label="Low risk" value={`${counts.low || 0} (${pct(counts.low || 0)}%)`} hint="Low = <30% predicted DNA." />
        </Card>
      </Section>

      <Section
        title="Visual summary"
        description="Charts are intentionally small so the page isn’t cluttered."
      >
        <Card title="Risk categories" subtitle="Distribution of predicted risk">
          <div style={{ height: 220 }}>
            <Doughnut
              data={doughnut}
              options={{
                maintainAspectRatio: false,
                plugins: { legend: { position: "bottom" } },
                cutout: "70%",
              }}
            />
          </div>
        </Card>
        <Card title="Counts" subtitle="How many appointments fall into each category">
          <div style={{ height: 220 }}>
            <Bar
              data={bar}
              options={{
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
              }}
            />
          </div>
        </Card>
      </Section>

      <Section
        title="What this means (plain language)"
        description="This is the part most dashboards miss. It explains what is happening and why it matters."
      >
        <Card
          title="How the risk is produced"
          subtitle="Prediction Agent"
          footer="The model outputs a probability of DNA (risk_score). We then bucket it into low/medium/high."
        >
          <div style={{ color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            The system trains a model on historical attendance outcomes. When new or upcoming appointments are loaded,
            the Prediction Agent scores each one and saves the result. Staff do not need to interpret ML internals—just
            the risk bands.
          </div>
        </Card>
        <Card
          title="What happens next automatically"
          subtitle="Reminder Agent"
          footer="Medium-risk schedule: 7 days + 48 hours."
        >
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap", marginBottom: 10 }}>
            <Pill tone="low">Low: 48 hours</Pill>
            <Pill tone="medium">Medium: 7 days + 48 hours</Pill>
            <Pill tone="high">High: 14 days + 7 days + 48 hours + phone-call flag</Pill>
          </div>
          <div style={{ color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            The Reminder Agent reads saved predictions and creates a reminder plan. Reminders are written into the
            database as planned actions so staff can review and audit the schedule.
          </div>
        </Card>
      </Section>
    </Page>
  )
}

