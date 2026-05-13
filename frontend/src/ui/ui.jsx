import { createContext, useContext, useEffect, useMemo, useState } from "react"
import "./ui.css"

const FigurePrefsCtx = createContext(null)

export function FigurePrefsProvider({ children }) {
  const [showFigures, setShowFigures] = useState(() => localStorage.getItem("show_figure_labels") === "1")

  useEffect(() => {
    localStorage.setItem("show_figure_labels", showFigures ? "1" : "0")
  }, [showFigures])

  const value = useMemo(() => ({ showFigures, setShowFigures }), [showFigures])
  return <FigurePrefsCtx.Provider value={value}>{children}</FigurePrefsCtx.Provider>
}

export function useFigurePrefs() {
  const ctx = useContext(FigurePrefsCtx)
  if (!ctx) throw new Error("FigurePrefsProvider missing")
  return ctx
}

export function Page({ title, subtitle, actions, figure, children }) {
  const { showFigures } = useFigurePrefs()
  return (
    <div className="page">
      <div className="pageHeader">
        <div>
          <div className="pageTitle">{title}</div>
          {subtitle ? <div className="pageSubtitle">{subtitle}</div> : null}
        </div>
        <div className="pageActions">
          {showFigures && figure ? <span className="figureTag">Figure {figure}</span> : null}
          {actions ? actions : null}
        </div>
      </div>
      {children}
    </div>
  )
}

export function Section({ title, description, right, children }) {
  return (
    <div className="section">
      <div className="sectionHeader">
        <div>
          <div className="sectionTitle">{title}</div>
          {description ? <div className="sectionDesc">{description}</div> : null}
        </div>
        {right ? <div>{right}</div> : null}
      </div>
      <div className="sectionBody">{children}</div>
    </div>
  )
}

export function Card({ title, subtitle, children, footer }) {
  return (
    <div className="card">
      {title || subtitle ? (
        <div className="cardHeader">
          <div>
            {title ? <div className="cardTitle">{title}</div> : null}
            {subtitle ? <div className="cardSubtitle">{subtitle}</div> : null}
          </div>
        </div>
      ) : null}
      <div className="cardBody">{children}</div>
      {footer ? <div className="cardFooter">{footer}</div> : null}
    </div>
  )
}

export function Kpi({ label, value, hint }) {
  return (
    <div className="kpi">
      <div className="kpiLabel">{label}</div>
      <div className="kpiValue">{value}</div>
      {hint ? <div className="kpiHint">{hint}</div> : null}
    </div>
  )
}

export function Pill({ tone = "neutral", children }) {
  return <span className={`pill pill-${tone}`}>{children}</span>
}

export function EmptyState({ title, description, action }) {
  return (
    <div className="empty">
      <div className="emptyTitle">{title}</div>
      {description ? <div className="emptyDesc">{description}</div> : null}
      {action ? <div className="emptyAction">{action}</div> : null}
    </div>
  )
}

export function Spinner({ size = 16 }) {
  return <span className="spinner" style={{ width: size, height: size }} aria-label="Loading" />
}

export function LoadingOverlay({ show, title = "Working…", subtitle }) {
  if (!show) return null
  return (
    <div className="overlay" role="status" aria-live="polite">
      <div className="overlayCard">
        <Spinner size={22} />
        <div>
          <div className="overlayTitle">{title}</div>
          {subtitle ? <div className="overlaySubtitle">{subtitle}</div> : null}
        </div>
      </div>
    </div>
  )
}

