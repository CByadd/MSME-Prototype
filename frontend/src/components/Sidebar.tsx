import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Activity, BarChart2, BellRing, Settings } from 'lucide-react'
import { clsx } from 'clsx'

const NAV = [
  { to: '/',          label: 'Overview',       icon: LayoutDashboard },
  { to: '/machine',   label: 'Machine Details', icon: Activity },
  { to: '/analytics', label: 'Analytics',       icon: BarChart2 },
  { to: '/alerts',    label: 'Alerts',          icon: BellRing },
  { to: '/settings',  label: 'Settings',        icon: Settings },
]

export function Sidebar() {
  return (
    <nav className="w-56 shrink-0 bg-white border-r border-surface-200 flex flex-col">
      <div className="px-4 py-4 border-b border-surface-200">
        <span className="text-sm font-bold tracking-widest text-brand-600 uppercase">
          RetroSense AI
        </span>
        <p className="text-xs text-gray-400 mt-0.5">Edge Gateway v0.1</p>
      </div>
      <ul className="flex-1 py-2">
        {NAV.map(({ to, label, icon: Icon }) => (
          <li key={to}>
            <NavLink
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                clsx(
                  'flex items-center gap-3 px-4 py-2.5 text-sm transition-colors',
                  isActive
                    ? 'bg-brand-50 text-brand-600 font-medium border-r-2 border-brand-500'
                    : 'text-gray-600 hover:bg-surface-50 hover:text-gray-900'
                )
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  )
}
