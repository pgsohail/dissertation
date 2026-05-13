import { useEffect, useMemo, useState } from "react"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, EmptyState, Kpi, LoadingOverlay, Page, Pill, Section, Spinner } from "../ui/ui"

function StatusPill({ status }) {
  if (status === "ok") return <Pill tone="low">OK</Pill>
  if (status === "error") return <Pill tone="high">Error</Pill>
  return <Pill tone="medium">Running</Pill>
}

export function AgentsPage() {
  const { token, role } = useAuth()
  const [items, setItems] = useState([])
  const [error, setError] = useState("")
  const [busy, setBusy] = useState(false)
  const [busyJob, setBusyJob] = useState("")

  async function refresh() {
    const data = await apiFetch("/admin/agents/latest", { token })
    setItems(data.items || [])
  }

  useEffect(() => {
    refresh().catch((e) => setError(e.message))
    const id = setInterval(() => refresh().catch(() => {}), 2000)
    return () => clearInterval(id)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token])

  async function run(job) {
    setBusy(true)
    setBusyJob(job)
    setError("")
    try {
      const started = await apiFetch("/admin/agents/run", { token, body: { job } })
      const runId = started.run_id
      // Keep overlay visible until the backend finishes the job.
      for (let i = 0; i < 600; i++) {
        const run = await apiFetch(`/admin/agents/runs/${runId}`, { token })
        await refresh()
        if (run.status !== "running") break
        await new Promise((r) => setTimeout(r, 500))
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
      setBusyJob("")
    }
  }

  const latest = items[0]
  const canRun = role === "admin"

  const explainer = useMemo(
    () => [
      {
        title: "Prediction Agent",
        text:
          "Loads the latest trained ML model, scores appointments with a DNA probability (risk_score), and writes low/medium/high risk categories back into SQLite so staff can prioritise.",
      },
      {
        title: "Reminder Agent",
        text:
          "Reads predictions and creates an auditable reminder schedule. It writes reminders into the database so they can be sent by the Dispatcher Agent when due.",
      },
      {
        title: "Dispatcher Agent (sender)",
        text:
          "Finds reminders that are due (planned_send_at <= now) and marks them as sent in real time (system delivery state).",
      },
    ],
    []
  )

  return (
    <Page
      title="Agents"
      subtitle="Run the system automatically from the UI and understand exactly what each agent does."
    >
      <LoadingOverlay
        show={busy}
        title={busyJob === "train" ? "Training model…" : "Running agent…"}
        subtitle={
          busyJob
            ? `Job: ${busyJob}. This may take a moment on large datasets.`
            : "Please wait…"
        }
      />
      {error ? <div className="error">{error}</div> : null}

      {canRun ? (
        <Section
          title="Run agents"
          description="These controls are prominent on purpose: this is where admins operate the pipeline."
        >
          <div className="actionPanel">
            <div className="actionPanelInner">
              <div className="actionPanelTitle">
                <div className="actionPanelTitleTop">Operational controls</div>
                <div className="actionPanelTitleSub">
                  Prediction → Reminders → Dispatcher (or run all). Training updates the model used for scoring.
                </div>
              </div>
              <div className="actionPanelButtons">
                <button className="btnPrimary" disabled={busy} onClick={() => run("prediction")}>
                  {busyJob === "prediction" ? (
                    <span className="btnIconRow">
                      <Spinner size={14} /> Running…
                    </span>
                  ) : (
                    "Run Prediction"
                  )}
                </button>
                <button className="btnWarn" disabled={busy} onClick={() => run("reminder")}>
                  {busyJob === "reminder" ? (
                    <span className="btnIconRow">
                      <Spinner size={14} /> Running…
                    </span>
                  ) : (
                    "Run Reminder"
                  )}
                </button>
                <button className="btnSuccess" disabled={busy} onClick={() => run("dispatcher")}>
                  {busyJob === "dispatcher" ? (
                    <span className="btnIconRow">
                      <Spinner size={14} /> Running…
                    </span>
                  ) : (
                    "Run Dispatcher"
                  )}
                </button>
                <button className="btnPrimary" disabled={busy} onClick={() => run("both")}>
                  {busyJob === "both" ? (
                    <span className="btnIconRow">
                      <Spinner size={14} /> Running…
                    </span>
                  ) : (
                    "Run Both"
                  )}
                </button>
                <button className="btnPrimary" disabled={busy} onClick={() => run("all")}>
                  {busyJob === "all" ? (
                    <span className="btnIconRow">
                      <Spinner size={14} /> Running…
                    </span>
                  ) : (
                    "Run All"
                  )}
                </button>
                <button className="btnDanger" disabled={busy} onClick={() => run("train")}>
                  {busyJob === "train" ? (
                    <span className="btnIconRow">
                      <Spinner size={14} /> Training…
                    </span>
                  ) : (
                    "Train Model"
                  )}
                </button>
              </div>
            </div>
          </div>
        </Section>
      ) : null}

      <Section title="What the agents are" description="Agents implemented from my proposal (real-time system state).">
        {explainer.map((x) => (
          <Card key={x.title} title={x.title}>
            <div style={{ color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>{x.text}</div>
          </Card>
        ))}
      </Section>

      <Section
        title="Latest runs"
        description={canRun ? "Click a button above to run them now." : "Only admins can run agents; others can view results."}
      >
        {!items.length ? (
          <div style={{ gridColumn: "1 / -1" }}>
            <EmptyState
              title="No agent runs yet"
              description="Run Prediction/Reminder to generate predictions and reminder plans."
            />
          </div>
        ) : (
          <>
            <Card
              title={`Latest run: ${latest.agent_name}`}
              subtitle={`Started ${new Date(latest.started_at).toLocaleString()}`}
              footer={latest.finished_at ? `Finished ${new Date(latest.finished_at).toLocaleString()}` : "Still running…"}
            >
              <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
                <StatusPill status={latest.status} />
                {latest.error ? <Pill tone="high">{latest.error}</Pill> : null}
              </div>
            </Card>

            {latest.result && latest.agent_name === "both" ? (
              <>
                <Card title="Prediction agent" subtitle="Scores stored in the database">
                  <Kpi
                    label="New predictions written"
                    value={latest.result.prediction?.scored ?? "—"}
                    hint="Rows inserted on first score for an appointment."
                  />
                  <div style={{ marginTop: 10, color: "var(--muted)", fontSize: 13 }}>
                    Updated existing: {latest.result.prediction?.updated ?? "—"}
                  </div>
                </Card>
                <Card title="Reminder agent" subtitle="Planned reminders written to the database">
                  <Kpi
                    label="New reminder rows"
                    value={latest.result.reminder?.created ?? "—"}
                    hint="Dispatcher will mark due reminders as sent."
                  />
                  <div style={{ marginTop: 10, color: "var(--muted)", fontSize: 13 }}>
                    Medium risk: 7 days + 48 hours before appointment.
                  </div>
                </Card>
              </>
            ) : null}

            {latest.result && latest.agent_name === "prediction" ? (
              <Card title="Prediction agent" subtitle="Last run output">
                <Kpi label="Scored (new)" value={latest.result.scored ?? "—"} />
                <div style={{ marginTop: 10, color: "var(--muted)", fontSize: 13 }}>Updated: {latest.result.updated ?? "—"}</div>
              </Card>
            ) : null}

            {latest.result && latest.agent_name === "reminder" ? (
              <Card title="Reminder agent" subtitle="Last run output">
                <Kpi label="Reminders created" value={latest.result.created ?? "—"} />
              </Card>
            ) : null}

            {latest.result && latest.agent_name === "train" ? (
              <Card title="Training" subtitle="Model registered for the Prediction Agent">
                <div style={{ color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
                  Best model: <b>{latest.result.best_model}</b>
                  <br />
                  Artifact: <code style={{ fontSize: 12 }}>{latest.result.artifact_path}</code>
                </div>
              </Card>
            ) : null}

            {latest.result && latest.agent_name === "dispatcher" ? (
              <Card title="Dispatcher agent" subtitle="Sending results">
                <Kpi label="Reminders marked as sent" value={latest.result.sent ?? "—"} />
                <div style={{ marginTop: 10, color: "var(--muted)", fontSize: 13 }}>
                  Checked at:{" "}
                  {latest.result.checked_at ? new Date(latest.result.checked_at).toLocaleString() : "—"}
                </div>
              </Card>
            ) : null}
          </>
        )}

        <div style={{ gridColumn: "1 / -1" }}>
        <Card title="History (last 20)" subtitle="Keeps a record of what ran and what happened.">
          <div className="tableWrap">
            <table>
              <thead>
                <tr>
                  <th>Job</th>
                  <th>Status</th>
                  <th>Started</th>
                  <th>Finished</th>
                </tr>
              </thead>
              <tbody>
                {items.map((r) => (
                  <tr key={r.id}>
                    <td>{r.agent_name}</td>
                    <td>{r.status}</td>
                    <td>{new Date(r.started_at).toLocaleString()}</td>
                    <td>{r.finished_at ? new Date(r.finished_at).toLocaleString() : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
        </div>
      </Section>
    </Page>
  )
}

