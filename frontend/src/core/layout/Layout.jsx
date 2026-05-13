import { Link, NavLink, Outlet } from "react-router-dom"
import { useAuth } from "../auth"
import { useFigurePrefs } from "../../ui/ui"
import "./layout.css"

function NavItem({ to, label }) {
  return (
    <NavLink className={({ isActive }) => `navItem ${isActive ? "active" : ""}`} to={to}>
      {label}
    </NavLink>
  )
}

function FigureToggle() {
  const { showFigures, setShowFigures } = useFigurePrefs()
  return (
    <label className="figureToggle">
      <input
        type="checkbox"
        checked={showFigures}
        onChange={(e) => setShowFigures(e.target.checked)}
      />
      <span>Figure labels</span>
    </label>
  )
}

export function Layout() {
  const { username, role, logout } = useAuth()
  const displayRole = role && username && role !== username ? role : ""
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="sideHeader">
          <Link className="brand" to="/">
            DNA Risk Dashboard
          </Link>
          <div className="sideTopic">
            A Proposal to Develop an AI-Powered Dashboard for Reducing NHS Outpatient Appointment No-Shows
          </div>
          <div className="sideMeta">
            <div className="sideName">Sohail Sadiq</div>
            <a className="sideEmail" href="mailto:u2885693@uel.ac.uk">u2885693@uel.ac.uk</a>
          </div>
        </div>

        <nav className="sidenav" aria-label="Dashboard">
          <NavItem to="/" label="Home" />
          <NavItem to="/risk" label="Risk" />
          <NavItem to="/predictions" label="Predictions" />
          <NavItem to="/trends" label="Trends" />
          <NavItem to="/model" label="Model" />
          <NavItem to="/agents" label="Agents" />
          <NavItem to="/reminders" label="Reminders" />
          <NavItem to="/simulations" label="Simulations" />
        </nav>

        <div className="sideFooter">
          <FigureToggle />
          <div className="userRow">
            <div className="userChip" title={`${username} (${role})`}>
              <span className="userChipName">{username}</span>
              {displayRole ? <span className="userChipRole">{displayRole}</span> : null}
            </div>
            <button className="btn" onClick={logout}>
              Logout
            </button>
          </div>
        </div>
      </aside>

      <main className="content">
        <Outlet />
      </main>
    </div>
  )
}

