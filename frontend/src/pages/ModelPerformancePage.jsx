import { useEffect, useMemo, useState } from "react"
import { Bar, Line } from "react-chartjs-2"
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
} from "chart.js"
import { apiFetch } from "../core/api"
import { useAuth } from "../core/auth"
import { Card, EmptyState, Page, Pill, Section } from "../ui/ui"

ChartJS.register(CategoryScale, LinearScale, BarElement, PointElement, LineElement, Tooltip, Legend)

export function ModelPerformancePage() {
  const { token } = useAuth()
  const [run, setRun] = useState(null)
  const [error, setError] = useState("")

  useEffect(() => {
    let mounted = true
    apiFetch("/dashboard/model/latest", { token })
      .then((d) => mounted && setRun(d.model_run))
      .catch((e) => mounted && setError(e.message))
    return () => {
      mounted = false
    }
  }, [token])

  const best = run?.metrics?.best
  const all = run?.metrics?.all

  const cm = best?.confusion_matrix
  const tn = cm?.[0]?.[0] ?? 0
  const fp = cm?.[0]?.[1] ?? 0
  const fn = cm?.[1]?.[0] ?? 0
  const tp = cm?.[1]?.[1] ?? 0

  const compareChart = useMemo(() => {
    if (!all) return null
    const labels = Object.keys(all)
    const metric = (k) => labels.map((m) => all[m]?.[k] ?? 0)
    return {
      labels,
      datasets: [
        { label: "Precision", data: metric("precision"), backgroundColor: "rgba(123,92,255,0.16)", borderColor: "rgba(123,92,255,0.45)", borderWidth: 1 },
        { label: "Recall", data: metric("recall"), backgroundColor: "rgba(43,201,255,0.12)", borderColor: "rgba(43,201,255,0.35)", borderWidth: 1 },
        { label: "F1", data: metric("f1"), backgroundColor: "rgba(255,208,80,0.14)", borderColor: "rgba(255,208,80,0.35)", borderWidth: 1 },
      ],
    }
  }, [all])

  const rocChart = useMemo(() => {
    const roc = best?.roc_curve
    if (!roc?.fpr?.length) return null
    const points = roc.fpr.map((x, i) => ({ x, y: roc.tpr[i] }))
    return {
      datasets: [
        {
          label: "ROC",
          data: points,
          borderColor: "rgba(79,70,229,0.9)",
          backgroundColor: "rgba(79,70,229,0.12)",
          tension: 0.25,
          pointRadius: 0,
        },
        {
          label: "Random",
          data: [
            { x: 0, y: 0 },
            { x: 1, y: 1 },
          ],
          borderColor: "rgba(107,114,128,0.55)",
          borderDash: [6, 6],
          pointRadius: 0,
        },
      ],
    }
  }, [best])

  return (
    <Page
      title="Model"
      subtitle="This page explains how accurate the prediction model is, and how to interpret the metrics safely."
      figure="5.5"
    >
      {error ? <div className="error">{error}</div> : null}

      {!run ? (
        <Section title="No model yet" description="Train a model to populate this page.">
          <div style={{ gridColumn: "1 / -1" }}>
            <EmptyState
              title="No model run found"
              description="Go to Agents → Train Model, then refresh this page."
            />
          </div>
        </Section>
      ) : (
        <>
          <Section title="Latest model run" description="The dashboard always uses the latest trained model artifact.">
            <Card title="Latest model" subtitle={`Trained: ${new Date(run.trained_at).toLocaleString()}`}>
              <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
                <Pill tone="neutral">Model: {run.model_name}</Pill>
                <Pill tone="neutral">ROC AUC: {best?.roc_auc != null ? best.roc_auc.toFixed(3) : "—"}</Pill>
              </div>
              <div style={{ marginTop: 10, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
                In imbalanced problems (DNAs are a minority), accuracy is misleading. We focus on precision/recall/F1 and
                compare models to choose the best trade-off.
              </div>
            </Card>

            <Card title="Best metrics (threshold 0.5)" subtitle="How the model behaved on the test split">
              <div style={{ display: "grid", gap: 6, color: "var(--text)" }}>
                <div>Precision: {(best?.precision ?? 0).toFixed(3)}</div>
                <div>Recall: {(best?.recall ?? 0).toFixed(3)}</div>
                <div>F1: {(best?.f1 ?? 0).toFixed(3)}</div>
              </div>
              <div style={{ marginTop: 10, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
                Precision answers: “When we flag high risk, how often are we correct?” Recall answers: “How many DNAs do
                we catch?” You typically tune this depending on staff capacity.
              </div>
            </Card>
          </Section>

          <Section title="Model comparison" description="Compare candidate models side-by-side (LogReg / RF / XGBoost).">
            <Card title="Precision / Recall / F1 by model" subtitle="Higher is better">
              <div style={{ height: 260 }}>
                {compareChart ? (
                  <Bar
                    data={compareChart}
                    options={{
                      maintainAspectRatio: false,
                      plugins: { legend: { position: "bottom" } },
                      scales: { y: { min: 0, max: 1 } },
                    }}
                  />
                ) : null}
              </div>
            </Card>

            <Card title="Candidate table" subtitle="Exact numbers">
              <div className="tableWrap">
                <table>
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Precision</th>
                      <th>Recall</th>
                      <th>F1</th>
                      <th>ROC AUC</th>
                    </tr>
                  </thead>
                  <tbody>
                    {all
                      ? Object.entries(all).map(([k, m]) => (
                          <tr key={k}>
                            <td>{k}</td>
                            <td>{(m.precision ?? 0).toFixed(3)}</td>
                            <td>{(m.recall ?? 0).toFixed(3)}</td>
                            <td>{(m.f1 ?? 0).toFixed(3)}</td>
                            <td>{m.roc_auc != null ? m.roc_auc.toFixed(3) : "—"}</td>
                          </tr>
                        ))
                      : null}
                  </tbody>
                </table>
              </div>
            </Card>
          </Section>

          <Section title="Confusion matrix" description="A clearer view than raw JSON.">
            <Card title="Counts" subtitle="Threshold 0.5">
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                <div><b>TN</b> (correct non-DNA): {tn}</div>
                <div><b>FP</b> (flagged but attended): {fp}</div>
                <div><b>FN</b> (missed DNAs): {fn}</div>
                <div><b>TP</b> (correct DNAs): {tp}</div>
              </div>
              <div style={{ marginTop: 10, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
                If FP is high, staff may waste effort on low-need patients. If FN is high, the system misses DNAs. The
                “best” balance depends on operational capacity.
              </div>
            </Card>
            <Card title="What to do next" subtitle="Operational guidance">
              <ul style={{ margin: 0, paddingLeft: 18, color: "var(--muted)", fontSize: 13, lineHeight: 1.5 }}>
                <li>If staff capacity is limited, increase the risk threshold for “high”.</li>
                <li>If DNAs are very costly, prioritise higher recall (catch more DNAs) and accept more FP.</li>
                <li>Use Simulations to estimate cost savings under different strategies.</li>
              </ul>
            </Card>
          </Section>

          <Section title="ROC curve" description="Ranking quality across thresholds (AUC summarises this curve).">
            <Card title="ROC curve" subtitle="TPR vs FPR">
              <div style={{ height: 280 }}>
                {rocChart ? (
                  <Line
                    data={rocChart}
                    options={{
                      maintainAspectRatio: false,
                      parsing: false,
                      plugins: { legend: { position: "bottom" } },
                      scales: {
                        x: { type: "linear", min: 0, max: 1, title: { display: true, text: "False Positive Rate" } },
                        y: { min: 0, max: 1, title: { display: true, text: "True Positive Rate" } },
                      },
                    }}
                  />
                ) : (
                  <div className="prose">
                    ROC curve data will appear after you train a model again (Agents → Train Model).
                  </div>
                )}
              </div>
            </Card>
            <Card title="How to interpret" subtitle="Plain-language explanation">
              <div className="prose">
                A curve closer to the top-left is better. AUC is the probability the model ranks a random DNA higher
                than a random attended appointment. This is about ranking quality, not workload at a specific threshold.
              </div>
            </Card>
          </Section>
        </>
      )}
    </Page>
  )
}

