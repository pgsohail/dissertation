import { useEffect, useState } from "react"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, EmptyState, Page, Pill, Section } from "../ui/ui"

function formatWhen(iso) {
  const d = new Date(iso)
  return d.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  })
}

export function RemindersPage() {
  const { token, role } = useAuth()
  const [items, setItems] = useState([])
  const [error, setError] = useState("")
  const [autoRefresh, setAutoRefresh] = useState(true)

  async function load() {
    const d = await apiFetch("/dashboard/reminders?limit=300", { token })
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
  }, [token, autoRefresh])

  return (
    <Page
      title="Reminders"
      subtitle="Audit view of planned and sent reminders. This supports transparency and governance in my thesis."
      figure="5.7"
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
        title="What this page is"
        description="A log of reminder actions (planned → sent). Scheduler/admin roles use this to monitor the system."
      >
        <Card title="Access" subtitle="Role-based view">
          <div className="prose">
            Your role is <b>{role}</b>. If you cannot see reminders, login as <b>admin</b> or <b>scheduler</b>.
          </div>
        </Card>
        <Card title="How reminders change" subtitle="State machine">
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
            <Pill tone="medium">planned</Pill>
            <Pill tone="low">sent</Pill>
          </div>
          <div className="prose" style={{ marginTop: 10 }}>
            The Reminder Agent writes <b>planned</b> reminders. The Dispatcher/Sender updates due reminders to <b>sent</b>.
          </div>
        </Card>
      </Section>

      <Section title="Latest reminders" description="Most recent by planned send time.">
        <div style={{ gridColumn: "1 / -1" }}>
          <Card title="Reminder log" subtitle={`Showing ${items.length} items`}>
            {!items.length ? (
              <EmptyState
                title="No reminders yet"
                description="Run Agents → Run Reminder, then Run Dispatcher/Sender."
              />
            ) : (
              <div className="tableWrap">
                <table>
                  <thead>
                    <tr>
                      <th>Status</th>
                      <th>Planned send</th>
                      <th>Appointment</th>
                      <th>Specialty</th>
                      <th>Template</th>
                      <th>Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    {items.map((r) => (
                      <tr key={r.id}>
                        <td>
                          <Pill tone={r.status === "sent" ? "low" : "medium"}>{r.status}</Pill>
                        </td>
                        <td>{formatWhen(r.planned_send_at)}</td>
                        <td>{formatWhen(r.appointment_datetime)}</td>
                        <td>{r.specialty}</td>
                        <td>{r.template}</td>
                        <td style={{ whiteSpace: "normal" }}>{r.notes || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </div>
      </Section>
    </Page>
  )
}

