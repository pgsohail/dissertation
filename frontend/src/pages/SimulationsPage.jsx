import { useMemo, useState } from "react"
import { Bar } from "react-chartjs-2"
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from "chart.js"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, EmptyState, Kpi, Page, Pill, Section } from "../ui/ui"

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend)

export function SimulationsPage() {
  const { token } = useAuth()
  const [low, setLow] = useState(0.97)
  const [medium, setMedium] = useState(0.9)
  const [high, setHigh] = useState(0.8)
  const [result, setResult] = useState(null)
  const [error, setError] = useState("")

  const multipliers = useMemo(() => ({ low, medium, high }), [low, medium, high])

  async function run() {
    setError("")
    try {
      const data = await apiFetch("/dashboard/simulations/run", { token, body: { multipliers } })
      setResult(data)
    } catch (e) {
      setError(e.message)
    }
  }

  const breakdownChart = useMemo(() => {
    if (!result?.breakdown) return null
    const cats = ["low", "medium", "high"].filter((c) => result.breakdown[c])
    return {
      labels: cats,
      datasets: [
        {
          label: "Baseline expected DNAs",
          data: cats.map((c) => result.breakdown[c].baseline_expected_dnas),
          backgroundColor: "rgba(15,23,42,0.08)",
          borderColor: "rgba(15,23,42,0.18)",
          borderWidth: 1,
        },
        {
          label: "After reminders (simulated)",
          data: cats.map((c) => result.breakdown[c].adjusted_expected_dnas),
          backgroundColor: "rgba(123,92,255,0.16)",
          borderColor: "rgba(123,92,255,0.45)",
          borderWidth: 1,
        },
      ],
    }
  }, [result])

  return (
    <Page
      title="Simulations"
      subtitle="A transparent ‘what-if’ calculator: estimate how reminder strength changes expected DNAs and potential savings."
      figure="5.6"
      actions={
        <button className="btn" onClick={run}>
          Run simulation
        </button>
      }
    >
      {error ? <div className="error">{error}</div> : null}

      <Section title="Inputs" description="Multipliers apply to predicted DNA probability per risk band. Lower = stronger intervention.">
        <Card title="Reminder strength settings" subtitle="Example: 0.80 means reduce expected DNAs by ~20% for that band">
          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12 }}>
            <label>
              <div style={{ fontSize: 12, fontWeight: 700, color: "var(--muted)", marginBottom: 6 }}>Low multiplier</div>
              <input value={low} type="number" step="0.01" onChange={(e) => setLow(Number(e.target.value))} />
            </label>
            <label>
              <div style={{ fontSize: 12, fontWeight: 700, color: "var(--muted)", marginBottom: 6 }}>Medium multiplier</div>
              <input value={medium} type="number" step="0.01" onChange={(e) => setMedium(Number(e.target.value))} />
            </label>
            <label>
              <div style={{ fontSize: 12, fontWeight: 700, color: "var(--muted)", marginBottom: 6 }}>High multiplier</div>
              <input value={high} type="number" step="0.01" onChange={(e) => setHigh(Number(e.target.value))} />
            </label>
          </div>
          <div style={{ marginTop: 12, display: "flex", gap: 10, flexWrap: "wrap" }}>
            <Pill tone="low">Low: 48 hours reminder</Pill>
            <Pill tone="medium">Medium: 7 days + 48 hours</Pill>
            <Pill tone="high">High: 14 + 7 + 48 hours + phone flag</Pill>
          </div>
        </Card>
        <Card title="How to interpret" subtitle="Plain-language guidance">
          <div style={{ color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            This is not a guarantee—it's an estimate based on predicted risk. Use it to compare strategies, not to claim
            exact outcomes. In a real evaluation, you would measure DNA rates before/after the policy.
          </div>
        </Card>
      </Section>

      <Section title="Results" description="Run a simulation to populate these cards.">
        {!result ? (
          <div style={{ gridColumn: "1 / -1" }}>
            <EmptyState
              title="No results yet"
              description="Click “Run simulation” to calculate baseline vs adjusted expected DNAs."
              action={<button className="btn" onClick={run}>Run simulation</button>}
            />
          </div>
        ) : (
          <>
            <Card><Kpi label="Baseline expected DNAs" value={result.baseline_expected_dnas.toFixed(1)} /></Card>
            <Card><Kpi label="After reminders (simulated)" value={result.adjusted_expected_dnas.toFixed(1)} /></Card>
            <Card><Kpi label="Saved DNAs" value={result.saved_dnas.toFixed(1)} /></Card>
            <Card><Kpi label="Saved GBP (using £165/DNA)" value={`£${Math.round(result.saved_gbp).toLocaleString()}`} /></Card>

            <Card title="By risk category" subtitle="Baseline vs simulated after reminders">
              <div style={{ height: 260 }}>
                {breakdownChart ? (
                  <Bar
                    data={breakdownChart}
                    options={{
                      maintainAspectRatio: false,
                      plugins: { legend: { position: "bottom" } },
                    }}
                  />
                ) : null}
              </div>
            </Card>
            <Card title="What to do next" subtitle="Link simulation back to operations">
              <ul style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
                <li>If high-risk savings dominate, prioritise phone follow-ups for high-risk patients.</li>
                <li>If medium-risk dominates (common), refine templates and ensure reminders are delivered reliably.</li>
                <li>Track trends weekly to validate whether the policy works in practice.</li>
              </ul>
            </Card>
          </>
        )}
      </Section>
    </Page>
  )
}

