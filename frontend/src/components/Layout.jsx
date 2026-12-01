import { NavLink, Outlet } from 'react-router-dom'
import { useFetch } from '../hooks/useFetch'
import { api } from '../api'

const NAV = [
  { to: '/overview', label: 'Global Overview' },
  { to: '/forecast', label: 'Demand Forecasting' },
  { to: '/markets', label: 'Market Intelligence' },
  { to: '/insights', label: 'AI Insights' },
  { to: '/inventory', label: 'Inventory' },
  { to: '/data', label: 'Data Explorer' },
]

export default function Layout() {
  const { data: health } = useFetch(() => api.health(), [])

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">◆</span>
          <span className="brand-name">AutoCast AI</span>
        </div>
        <nav>
          {NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                'nav-link' + (isActive ? ' active' : '')
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: 4 }}>
        {health ? (
          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
            <div className="status-dot ok" /> {health.model_version} · {health.status}
          </div>
        ) : (
          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
            <div className="status-dot" /> connecting…
          </div>
        )}
        <div style={{ fontSize: 10, color: '#9ca3af', lineHeight: 1.4, marginTop: 6 }}>
          Data: Ember (CC BY 4.0) · VehiclesDB (CC BY 4.0)<br />
          Inventory is synthetic demo data.
        </div>
      </div>
      </aside>
      <main className="content">
        <Outlet />
      </main>
    </div>
  )
}