
import { useEffect, useState } from 'react'
import {
  LayoutDashboard, CarFront, Bike, Bus, Truck,
  Activity, Radio, RefreshCw, Clock3, ArrowUpRight,
  ArrowDownRight, Database, AlertCircle, Menu
} from 'lucide-react'

import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis,
  CartesianGrid, Tooltip, PieChart, Pie, Cell,
  BarChart, Bar
} from 'recharts'

import './App.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const COLORS = ['#38bdf8', '#818cf8', '#34d399', '#fbbf24']

function App() {
  const [metrics, setMetrics] = useState(null)
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function fetchDashboardData() {
    try {
      const [metricsResponse, eventsResponse] = await Promise.all([
        fetch(`${API}/metrics`),
        fetch(`${API}/events/recent`)
      ])

      if (!metricsResponse.ok || !eventsResponse.ok) {
        throw new Error('FastAPI returned an unsuccessful response.')
      }

      const metricsData = await metricsResponse.json()
      const eventsData = await eventsResponse.json()

      setMetrics(metricsData)
      setEvents(eventsData)
      setError('')
    } catch (err) {
      setError('Unable to connect to FastAPI. Check that your backend is running.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDashboardData()
    const interval = setInterval(fetchDashboardData, 5000)
    return () => clearInterval(interval)
  }, [])

  const vehicleData = metrics ? [
    { name: 'Cars', value: metrics.cars || 0 },
    { name: 'Motorcycles', value: metrics.motorcycles || 0 },
    { name: 'Buses', value: metrics.buses || 0 },
    { name: 'Trucks', value: metrics.trucks || 0 }
  ] : []

  const directionData = [
    {
      name: 'Up',
      value: events.filter(event => event.direction === 'Up').length
    },
    {
      name: 'Down',
      value: events.filter(event => event.direction === 'Down').length
    }
  ]

  const stats = [
    {
      title: 'Total Vehicles',
      value: metrics?.total_vehicles ?? '--',
      icon: CarFront,
      color: 'blue',
      description: 'Recorded crossings'
    },
    {
      title: 'Cars',
      value: metrics?.cars ?? '--',
      icon: CarFront,
      color: 'purple',
      description: 'Passenger vehicles'
    },
    {
      title: 'Motorcycles',
      value: metrics?.motorcycles ?? '--',
      icon: Bike,
      color: 'green',
      description: 'Two-wheelers'
    },
    {
      title: 'Buses',
      value: metrics?.buses ?? '--',
      icon: Bus,
      color: 'orange',
      description: 'Public transport'
    },
    {
      title: 'Trucks',
      value: metrics?.trucks ?? '--',
      icon: Truck,
      color: 'pink',
      description: 'Heavy vehicles'
    }
  ]

  function formatDate(value) {
    if (!value) return '--'
    const date = new Date(value)
    return Number.isNaN(date.getTime())
      ? '--'
      : date.toLocaleString()
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Activity size={23} /></div>
          <div>
            <h2>Velo<span>City</span></h2>
            <p>INTELLIGENT TRAFFIC</p>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav className="navigation">
          <a className="nav-link active" href="#overview">
            <LayoutDashboard size={19} />
            Overview
          </a>
          <a className="nav-link" href="#analytics">
            <Activity size={19} />
            Analytics
          </a>
          <a className="nav-link" href="#events">
            <Radio size={19} />
            Vehicle Events
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="system-card">
            <div className="system-heading">
              <span className="live-dot" />
              System status
            </div>
            <p>{error ? 'Backend disconnected' : 'Monitoring dashboard'}</p>
            <small>FastAPI · PostgreSQL</small>
          </div>
          <p className="version">VELOCITY ANALYTICS · v1.0</p>
        </div>
      </aside>

      <main className="main-content" id="overview">
        <header className="topbar">
          <div>
            <div className="eyebrow">TRAFFIC INTELLIGENCE / OVERVIEW</div>
            <h1>Command Center</h1>
            <p className="page-subtitle">
              Real-time vehicle monitoring and traffic insights.
            </p>
          </div>

          <div className="topbar-actions">
            <div className="live-indicator">
              <span className="live-dot" />
              LIVE MONITORING
            </div>
            <button className="refresh-button" onClick={fetchDashboardData}>
              <RefreshCw size={16} />
              Refresh
            </button>
          </div>
        </header>

        {error && (
          <div className="error-banner">
            <AlertCircle size={18} />
            {error}
          </div>
        )}

        <section className="stats-grid">
          {stats.map((item) => {
            const Icon = item.icon
            return (
              <div className="stat-card" key={item.title}>
                <div className="stat-top">
                  <div className={`stat-icon ${item.color}`}>
                    <Icon size={21} />
                  </div>
                  <ArrowUpRight className="stat-arrow" size={18} />
                </div>
                <p className="stat-title">{item.title}</p>
                <h2>{loading ? '...' : item.value}</h2>
                <p className="stat-description">{item.description}</p>
              </div>
            )
          })}
        </section>

        <section className="charts-grid" id="analytics">
          <div className="panel vehicle-panel">
            <div className="panel-header">
              <div>
                <h3>Vehicle Distribution</h3>
                <p>Breakdown by detected vehicle category</p>
              </div>
              <span className="panel-tag">ALL RECORDS</span>
            </div>

            {metrics && metrics.total_vehicles > 0 ? (
              <div className="distribution-content">
                <div className="donut-chart">
                  <ResponsiveContainer width="100%" height={230}>
                    <PieChart>
                      <Pie
                        data={vehicleData}
                        dataKey="value"
                        nameKey="name"
                        innerRadius={65}
                        outerRadius={92}
                        paddingAngle={4}
                        stroke="none"
                      >
                        {vehicleData.map((entry, index) => (
                          <Cell key={entry.name} fill={COLORS[index]} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          background: '#151f32',
                          border: '1px solid #2b3a51',
                          borderRadius: '10px',
                          color: '#fff'
                        }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                  <div className="donut-center">
                    <strong>{metrics.total_vehicles}</strong>
                    <span>VEHICLES</span>
                  </div>
                </div>

                <div className="legend">
                  {vehicleData.map((item, index) => (
                    <div className="legend-item" key={item.name}>
                      <span
                        className="legend-dot"
                        style={{ background: COLORS[index] }}
                      />
                      <span>{item.name}</span>
                      <strong>{item.value}</strong>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="empty-chart">
                <Activity size={30} />
                <p>{loading ? 'Loading analytics...' : 'No vehicle records yet'}</p>
              </div>
            )}
          </div>

          <div className="panel direction-panel">
            <div className="panel-header">
              <div>
                <h3>Traffic Direction</h3>
                <p>Direction of the latest 100 recorded events</p>
              </div>
              <span className="panel-tag">RECENT EVENTS</span>
            </div>

            <div className="direction-cards">
              <div className="direction-card">
                <div className="direction-icon up"><ArrowUpRight size={20} /></div>
                <span>UPWARD</span>
                <strong>{directionData[0].value}</strong>
              </div>
              <div className="direction-card">
                <div className="direction-icon down"><ArrowDownRight size={20} /></div>
                <span>DOWNWARD</span>
                <strong>{directionData[1].value}</strong>
              </div>
            </div>

            <div className="direction-chart">
              <ResponsiveContainer width="100%" height={155}>
                <BarChart data={directionData} barSize={55}>
                  <CartesianGrid stroke="#263449" vertical={false} />
                  <XAxis dataKey="name" stroke="#8190a5" tickLine={false} axisLine={false} />
                  <YAxis stroke="#8190a5" tickLine={false} axisLine={false} allowDecimals={false} />
                  <Tooltip
                    contentStyle={{
                      background: '#151f32',
                      border: '1px solid #2b3a51',
                      borderRadius: '10px',
                      color: '#fff'
                    }}
                  />
                  <Bar dataKey="value" fill="#38bdf8" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </section>

        <section className="panel events-panel" id="events">
          <div className="panel-header events-heading">
            <div>
              <h3>Recent Vehicle Events</h3>
              <p>Latest records received from the detection system</p>
            </div>
            <span className="event-count">{events.length} RECORDS</span>
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>VEHICLE ID</th>
                  <th>VEHICLE TYPE</th>
                  <th>COLOR</th>
                  <th>DIRECTION</th>
                  <th>CAMERA</th>
                  <th>TIMESTAMP</th>
                </tr>
              </thead>
              <tbody>
                {events.length > 0 ? events.slice(0, 10).map((event) => (
                  <tr key={event.id}>
                    <td className="id-cell">#{event.vehicle_id ?? '--'}</td>
                    <td>{event.vehicle_type}</td>
                    <td>{event.color || '--'}</td>
                    <td>
                      <span className={`direction-badge ${event.direction === 'Up' ? 'up-badge' : 'down-badge'}`}>
                        {event.direction || 'Unknown'}
                      </span>
                    </td>
                    <td>{event.camera_id || '--'}</td>
                    <td className="time-cell">
                      <Clock3 size={14} />
                      {formatDate(event.event_timestamp)}
                    </td>
                  </tr>
                )) : (
                  <tr>
                    <td colSpan="6" className="no-events">
                      {loading ? 'Loading vehicle events...' : 'No vehicle events available yet.'}
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <footer className="footer">
          <span><Database size={14} /> Powered by FastAPI + PostgreSQL</span>
          <span>Data refreshes every 5 seconds</span>
        </footer>
      </main>
    </div>
  )
}

export default App
