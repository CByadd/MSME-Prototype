import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AppLayout } from './layouts/AppLayout'
import { OverviewPage }       from './pages/OverviewPage'
import { MachineDetailsPage } from './pages/MachineDetailsPage'
import { AnalyticsPage }      from './pages/AnalyticsPage'
import { AlertsPage }         from './pages/AlertsPage'
import { SettingsPage }       from './pages/SettingsPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index             element={<OverviewPage />} />
          <Route path="machine"    element={<MachineDetailsPage />} />
          <Route path="analytics"  element={<AnalyticsPage />} />
          <Route path="alerts"     element={<AlertsPage />} />
          <Route path="settings"   element={<SettingsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
