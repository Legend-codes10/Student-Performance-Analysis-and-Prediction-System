import { useEffect, useState } from 'react'
import { getSummary, getTopStudents } from '../api'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [topStudents, setTopStudents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([getSummary(), getTopStudents(5)])
      .then(([s, t]) => {
        setSummary(s.data)
        setTopStudents(t.data)
      })
      .catch(() => setError('Failed to load dashboard. Is the backend running?'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="empty">Loading dashboard…</p>
  if (error) return <div className="error-box">{error}</div>

  const passRate =
    summary.total_grades > 0
      ? Math.round((summary.passing_grades / summary.total_grades) * 100)
      : 0

  return (
    <div>
      <h1 className="page-title">Dashboard</h1>

      <div className="stat-grid">
        {[
          { label: 'Total Students', value: summary.total_students },
          { label: 'Total Grades', value: summary.total_grades },
          { label: 'Average Score', value: `${summary.average_score}%` },
          { label: 'Pass Rate', value: `${passRate}%` },
          { label: 'Failing Grades', value: summary.failing_grades },
        ].map((s) => (
          <div className="stat-card" key={s.label}>
            <div className="value">{s.value}</div>
            <div className="label">{s.label}</div>
          </div>
        ))}
      </div>

      <div className="card">
        <div className="section-header">
          <h2>🏆 Top Students</h2>
          <Link to="/analytics" className="btn btn-ghost">View Full Analytics</Link>
        </div>
        {topStudents.length === 0 ? (
          <p className="empty">No grade data yet. <Link to="/grades">Add some grades →</Link></p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Name</th>
                  <th>Course</th>
                  <th>Avg Score</th>
                  <th>Grades</th>
                </tr>
              </thead>
              <tbody>
                {topStudents.map((s, i) => (
                  <tr key={s.id}>
                    <td>{i + 1}</td>
                    <td>
                      <Link to={`/students/${s.id}`}>{s.name}</Link>
                    </td>
                    <td>{s.course}</td>
                    <td>
                      <span
                        className={`badge ${
                          s.average_score >= 70
                            ? 'badge-green'
                            : s.average_score >= 50
                            ? 'badge-warn'
                            : 'badge-red'
                        }`}
                      >
                        {s.average_score}%
                      </span>
                    </td>
                    <td>{s.total_grades}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
