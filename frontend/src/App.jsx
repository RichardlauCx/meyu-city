import { useEffect, useRef, useState } from 'react'

const API = import.meta.env.VITE_API_URL || '/api/v1'

const ROLES = {
  'Gov Admin': 'gov-admin-token',
  Staff: 'staff-token',
  Public: 'public-token',
  Partner: 'partner-token',
}

const MODULES = {
  area_governance: 'Area Governance',
  parking: 'Parking',
  public_safety: 'Public Safety',
  smart_roads: 'Smart Roads',
  gov_services: 'Gov Services',
  religious_multicultural: 'Religious & Multicultural',
}

async function api(token, path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      Authorization: `Bearer ${token}`,
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...options.headers,
    },
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `HTTP ${res.status}`)
  }
  return res.json().catch(() => ({}))
}

function Dashboard({ token }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api(token, '/gov-admin/dashboard').then(setData).catch((e) => setError(e.message))
  }, [token])

  if (error) return <div className="card" style={{ color: 'var(--danger)' }}>{error}</div>
  if (!data) return <div className="card">Loading dashboard...</div>

  return (
    <div>
      <div className="grid">
        <div className="card">
          <h3>Total Events</h3>
          <p style={{ fontSize: '1.5rem', fontWeight: 700 }}>{data.total_events}</p>
        </div>
      </div>
      <div className="grid">
        {Object.entries(data.by_status || {}).map(([k, v]) => (
          <div className="card" key={k}>
            <h4>{k}</h4>
            <p>{v}</p>
          </div>
        ))}
      </div>
      <div className="grid">
        {Object.entries(data.by_module || {}).map(([k, v]) => (
          <div className="card" key={k}>
            <h4>{k}</h4>
            <p>{v}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

function Events({ token }) {
  const [events, setEvents] = useState([])
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('')

  const load = () =>
    api(token, '/events')
      .then(setEvents)
      .catch((e) => setError(e.message))

  useEffect(() => {
    load()
  }, [token])

  const filtered = events.filter(
    (e) =>
      (e.reference_no || '').includes(filter) ||
      (e.description || '').toLowerCase().includes(filter.toLowerCase())
  )

  return (
    <div>
      <div className="card" style={{ marginBottom: '1rem' }}>
        <input
          placeholder="Search reference or description"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          style={{ width: '100%' }}
        />
      </div>
      {error && <div className="card" style={{ color: 'var(--danger)' }}>{error}</div>}
      <table>
        <thead>
          <tr>
            <th>Ref</th>
            <th>Module</th>
            <th>Status</th>
            <th>Priority</th>
            <th>Location</th>
            <th>Description</th>
            <th>AI Summary</th>
          </tr>
        </thead>
        <tbody>
          {filtered.map((e) => (
            <tr key={e.id}>
              <td>{e.reference_no}</td>
              <td>{e.module}</td>
              <td>{e.status}</td>
              <td>{e.priority}</td>
              <td>{e.location_text || `${e.lat}, ${e.lon}`}</td>
              <td>{e.description}</td>
              <td>{e.ai_summary || '-'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function AuditLogs({ token }) {
  const [logs, setLogs] = useState([])
  useEffect(() => {
    api(token, '/gov-admin/audit-logs?limit=50').then(setLogs).catch(() => {})
  }, [token])
  return (
    <table>
      <thead>
        <tr>
          <th>Time</th>
          <th>User</th>
          <th>Action</th>
          <th>Resource</th>
          <th>ID</th>
        </tr>
      </thead>
      <tbody>
        {logs.map((l) => (
          <tr key={l.id}>
            <td>{new Date(l.timestamp).toLocaleString()}</td>
            <td>{l.user_id}</td>
            <td>{l.action}</td>
            <td>{l.resource}</td>
            <td>{l.resource_id}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

function StaffTasks({ token }) {
  const [tasks, setTasks] = useState([])
  const [error, setError] = useState('')
  const load = () =>
    api(token, '/staff/tasks').then(setTasks).catch((e) => setError(e.message))

  useEffect(() => {
    load()
  }, [token])

  const complete = async (id) => {
    await api(token, `/staff/tasks/${id}/complete`, { method: 'POST' })
    load()
  }

  return (
    <div>
      {error && <div className="card" style={{ color: 'var(--danger)' }}>{error}</div>}
      <table>
        <thead>
          <tr>
            <th>Ref</th>
            <th>Module</th>
            <th>Priority</th>
            <th>Description</th>
            <th>AI Summary</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {tasks.map((t) => (
            <tr key={t.id}>
              <td>{t.reference_no}</td>
              <td>{t.module}</td>
              <td>{t.priority}</td>
              <td>{t.description}</td>
              <td>{t.ai_summary || '-'}</td>
              <td>
                <button onClick={() => complete(t.id)}>Complete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function PublicReport({ token }) {
  const [form, setForm] = useState({
    module: 'area_governance',
    description: '',
    location_text: '',
    priority: 2,
  })
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const res = await api(token, '/public/reports', {
        method: 'POST',
        body: JSON.stringify(form),
      })
      setResult(res)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="card" style={{ maxWidth: 480 }}>
      <h3>Submit a report</h3>
      {error && <div style={{ color: 'var(--danger)' }}>{error}</div>}
      {result && (
        <div style={{ color: 'var(--success)' }}>
          Reported: <strong>{result.reference_no}</strong>
        </div>
      )}
      <form onSubmit={submit}>
        <label>
          Module
          <select
            value={form.module}
            onChange={(e) => setForm({ ...form, module: e.target.value })}
          >
            {Object.entries(MODULES).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        </label>
        <label>
          Description
          <textarea
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            required
          />
        </label>
        <label>
          Location
          <input
            value={form.location_text}
            onChange={(e) => setForm({ ...form, location_text: e.target.value })}
          />
        </label>
        <label>
          Priority (1-4)
          <input
            type="number"
            min={1}
            max={4}
            value={form.priority}
            onChange={(e) => setForm({ ...form, priority: Number(e.target.value) })}
          />
        </label>
        <button type="submit">Submit</button>
      </form>
    </div>
  )
}

function PublicFeedback({ token }) {
  const [form, setForm] = useState({ event_id: '', rating: 4, comment: '' })
  const [result, setResult] = useState(null)
  const submit = async (e) => {
    e.preventDefault()
    const res = await api(token, '/public/feedback', {
      method: 'POST',
      body: JSON.stringify({ ...form, event_id: Number(form.event_id) }),
    })
    setResult(res)
  }
  return (
    <div className="card" style={{ maxWidth: 480 }}>
      <h3>Feedback / Appeal</h3>
      {result && <div style={{ color: 'var(--success)' }}>Submitted #{result.id}</div>}
      <form onSubmit={submit}>
        <label>
          Event ID
          <input
            value={form.event_id}
            onChange={(e) => setForm({ ...form, event_id: e.target.value })}
          />
        </label>
        <label>
          Rating (1-5)
          <input
            type="number"
            min={1}
            max={5}
            value={form.rating}
            onChange={(e) => setForm({ ...form, rating: Number(e.target.value) })}
          />
        </label>
        <label>
          Comment
          <textarea
            value={form.comment}
            onChange={(e) => setForm({ ...form, comment: e.target.value })}
          />
        </label>
        <button type="submit">Submit</button>
      </form>
    </div>
  )
}

function PartnerResources({ token }) {
  const [resources, setResources] = useState([])
  const load = () => api(token, '/partner/resources').then(setResources).catch(() => {})
  useEffect(() => {
    load()
  }, [token])

  const update = async (id, status, loadValue) => {
    await api(token, `/partner/resources/${id}/status?status=${status}&current_load=${loadValue}`, {
      method: 'POST',
    })
    load()
  }

  return (
    <table>
      <thead>
        <tr>
          <th>Name</th>
          <th>Type</th>
          <th>Status</th>
          <th>Capacity</th>
          <th>Load</th>
          <th>Update</th>
        </tr>
      </thead>
      <tbody>
        {resources.map((r) => (
          <tr key={r.id}>
            <td>{r.name}</td>
            <td>{r.resource_type}</td>
            <td>{r.status}</td>
            <td>{r.capacity}</td>
            <td>{r.current_load}</td>
            <td>
              <button onClick={() => update(r.id, 'operational', r.current_load || 0)}>
                Operational
              </button>{' '}
              <button onClick={() => update(r.id, 'degraded', r.current_load || 0)}>
                Degraded
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

function ModuleAnalytics({ token }) {
  const [module, setModule] = useState('smart_roads')
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const requestIdRef = useRef(0)

  const load = () => {
    setError('')
    const requestId = ++requestIdRef.current
    api(token, `/modules/${module}/analytics`)
      .then((res) => {
        if (requestId === requestIdRef.current) setData(res)
      })
      .catch((e) => {
        if (requestId === requestIdRef.current) setError(e.message)
      })
  }

  useEffect(() => {
    load()
  }, [token, module])

  return (
    <div>
      <div className="card" style={{ marginBottom: '1rem', display: 'flex', gap: '0.5rem' }}>
        <select value={module} onChange={(e) => setModule(e.target.value)}>
          {Object.entries(MODULES).map(([k, v]) => (
            <option key={k} value={k}>
              {v}
            </option>
          ))}
        </select>
        <button onClick={load}>Refresh</button>
      </div>
      {error && <div className="card" style={{ color: 'var(--danger)' }}>{error}</div>}
      {data && (
        <>
          <h3>{MODULES[data.module] || data.module}</h3>
          <p>
            <strong>Total events:</strong> {data.total_events}
          </p>
          <div className="grid">
            {Object.entries(data.by_status || {}).map(([k, v]) => (
              <div className="card" key={k}>
                <h4>{k}</h4>
                <p>{v}</p>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

function RoleTabs({ role, tab, setTab }) {
  const tabs = {
    'Gov Admin': ['Overview', 'Events', 'Module Analytics', 'Audit Logs'],
    Staff: ['My Tasks', 'Events'],
    Public: ['Report', 'Feedback'],
    Partner: ['Resources'],
  }
  return (
    <div className="tabs">
      {tabs[role].map((t) => (
        <button
          key={t}
          className={`tab ${tab === t ? 'active' : ''}`}
          onClick={() => setTab(t)}
        >
          {t}
        </button>
      ))}
    </div>
  )
}

function App() {
  const [role, setRole] = useState('Gov Admin')
  const [token, setToken] = useState(ROLES['Gov Admin'])
  const [tab, setTab] = useState('Overview')

  const changeRole = (r) => {
    setRole(r)
    setToken(ROLES[r])
    setTab(
      {
        'Gov Admin': 'Overview',
        Staff: 'My Tasks',
        Public: 'Report',
        Partner: 'Resources',
      }[r]
    )
  }

  return (
    <div className="app">
      <header>
        <h1>MEYU CITY</h1>
        <div className="controls">
          <select value={role} onChange={(e) => changeRole(e.target.value)}>
            {Object.keys(ROLES).map((r) => (
              <option key={r} value={r}>
                {r}
              </option>
            ))}
          </select>
          <input
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder="Bearer token"
            style={{ minWidth: 200 }}
          />
        </div>
      </header>
      <main>
        <RoleTabs role={role} tab={tab} setTab={setTab} />
        {role === 'Gov Admin' && tab === 'Overview' && <Dashboard token={token} />}
        {role === 'Gov Admin' && tab === 'Events' && <Events token={token} />}
        {role === 'Gov Admin' && tab === 'Module Analytics' && <ModuleAnalytics token={token} />}
        {role === 'Gov Admin' && tab === 'Audit Logs' && <AuditLogs token={token} />}
        {role === 'Staff' && tab === 'My Tasks' && <StaffTasks token={token} />}
        {role === 'Staff' && tab === 'Events' && <Events token={token} />}
        {role === 'Public' && tab === 'Report' && <PublicReport token={token} />}
        {role === 'Public' && tab === 'Feedback' && <PublicFeedback token={token} />}
        {role === 'Partner' && tab === 'Resources' && <PartnerResources token={token} />}
      </main>
    </div>
  )
}

export default App
