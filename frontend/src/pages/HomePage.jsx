import { useEffect, useState } from "react"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, Kpi, Page, Pill, Section } from "../ui/ui"

export function HomePage() {
  const { token } = useAuth()
  const [data, setData] = useState(null)
  const [error, setError] = useState("")

  useEffect(() => {
    let mounted = true
    apiFetch("/dashboard/summary", { token })
      .then((d) => mounted && setData(d))
      .catch((e) => mounted && setError(e.message))
    return () => {
      mounted = false
    }
  }, [token])

  return (
    <Page
      title="Overview"
      subtitle="A simple operational view: what’s happening now, what the system predicts, and what actions are planned."
      figure="5.1"
    >
      {error ? <div className="error">{error}</div> : null}

      <Section title="Right now" description="Key metrics updated from the database.">
        <Card>
          <Kpi label="Total appointments in DB" value={data?.total_appointments ?? "—"} />
        </Card>
        <Card>
          <Kpi label="Appointments scored" value={data?.appointments_scored ?? "—"} hint="Scored by the Prediction Agent." />
        </Card>
        <Card>
          <Kpi
            label="Avg predicted DNA risk"
            value={data?.avg_predicted_dna_risk != null ? `${Math.round(data.avg_predicted_dna_risk * 100)}%` : "—"}
            hint="Average predicted probability of DNA."
          />
        </Card>
        <Card>
          <Kpi
            label="Planned reminders"
            value={data?.reminders_planned ?? "—"}
            hint="Created by the Reminder Agent."
          />
        </Card>
        <Card>
          <Kpi
            label="Sent reminders"
            value={data?.reminders_sent ?? "—"}
            hint="Updated by the Dispatcher/Sender."
          />
        </Card>
      </Section>

      <Section
        title="Risk distribution"
        description="This tells staff how many appointments need extra attention."
      >
        <Card title="Counts by risk category" subtitle="Low <30%, Medium 30–60%, High ≥60%">
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
            <Pill tone="low">Low: {data?.risk_category_counts?.low ?? 0}</Pill>
            <Pill tone="medium">Medium: {data?.risk_category_counts?.medium ?? 0}</Pill>
            <Pill tone="high">High: {data?.risk_category_counts?.high ?? 0}</Pill>
            <Pill tone="neutral">
              Est. savings (estimate):{" "}
              {data?.estimated_savings_gbp != null ? `£${data.estimated_savings_gbp.toLocaleString()}` : "—"}
            </Pill>
          </div>
        </Card>
      </Section>

      <Section
        title="What is happening (in simple steps)"
        description="This system operationalises my thesis workflow using three cooperating agents."
      >
        <Card
          title="Agent 1 — Prediction Agent"
          subtitle="Scores upcoming appointments and writes risk back to the database."
          footer="Output: risk_score (probability of DNA) + risk_category (low/medium/high)."
        >
          <ol style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            <li>Load latest trained model (LogReg/RF/XGBoost whichever performed best).</li>
            <li>Read appointments from SQLite.</li>
            <li>Compute features (age group, specialty, IMD quintile, lead time, day-of-week, etc.).</li>
            <li>Predict DNA probability for each appointment.</li>
            <li>Save prediction results in the <code>predictions</code> table.</li>
          </ol>
        </Card>
        <Card
          title="Agent 2 — Reminder Agent"
          subtitle="Plans transparent reminders based on risk category."
          footer="Medium-risk policy (your request): 7 days + 48 hours."
        >
          <ol style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            <li>Read latest predictions from SQLite.</li>
            <li>For each appointment, decide reminder times using rules (auditable).</li>
            <li>
              Create <code>reminder_logs</code> rows so the system can send at the right times.
            </li>
            <li>These reminders are then picked up by the Dispatcher/Sender.</li>
          </ol>
        </Card>

        <Card
          title="Agent 3 — Dispatcher/Sender"
          subtitle="Executes reminders when they become due."
          footer="In this project it updates delivery status in the system (planned → sent)."
        >
          <ol style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
            <li>
              Find reminders where <code>planned_send_at ≤ now</code> and <code>status = planned</code>.
            </li>
            <li>Mark them as sent in the database.</li>
            <li>This makes reminders “real-time” in the dashboard (delivery state updates automatically).</li>
          </ol>
        </Card>
      </Section>
    </Page>
  )
}

