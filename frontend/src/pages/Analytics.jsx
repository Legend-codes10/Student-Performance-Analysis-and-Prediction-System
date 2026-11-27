import { useEffect, useState } from 'react'
import { getSummary, getTopStudents, getSubjectAverages } from '../api'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts'

const COLORS = ['#6366f1', '#22c55e', '#f59e0b', '#ef4444', '#06b6d4', '#a855f7', '#ec4899']

export default function Analytics() {
  const [summary, setSummary] = useState(null)
  const [topStudents, setTopStudents] = useState([])
  const [subjects, setSubjects] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([getSummary(), getTopStudents(10), getSubjectAverages()])
      .then(([s, t, sub]) => {
        setSummary(s.data)
        setTopStudents(t.data)
        setSubjects(sub.data)
      })
      .catch(() => setError('Failed to load analytics.'))
  }, [])

  if (error) return <div className="error-box">{error}</div>
  if (!summary) return <p className="empty">Loading analytics…</p>

  const pieData = [
    { name: 'Passing', value: summary.passing_grades },
    { name: 'Failing', value: summary.failing_grades },
  ]

  return (
    <div>
      <h1 className="page-title">Analytics</h1>

      <div className="stat-grid">
        {[
          { label: 'Total Students', value: summary.total_students },
          { label: 'Total Grades', value: summary.total_grades },
          { label: 'Avg Score', value: `${summary.average_score}%` },
          { label: 'Passing', value: summary.passing_grades },
          { label: 'Failing', value: summary.failing_grades },
        ].map((s) => (
          <div className="stat-card" key={s.label}>
            <div className="value">{s.value}</div>
            <div className="label">{s.label}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 20 }}>
        {/* Subject Averages Bar Chart */}
        <div className="card">
          <h2 style={{ marginBottom: 16 }}>📚 Subject Averages</h2>
          {subjects.length === 0 ? (
            <p className="empty">No data yet.</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={subjects} margin={{ top: 5, right: 10, left: 0, bottom: 40 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="subject" tick={{ fill: '#94a3b8', fontSize: 12 }} angle={-30} textAnchor="end" />
                <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
                  labelStyle={{ color: '#f1f5f9' }}
                />
                <Bar dataKey="average" fill="#6366f1" radius={[4, 4, 0, 0]} name="Avg Score" />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Pass vs Fail Pie Chart */}
        <div className="card">
          <h2 style={{ marginBottom: 16 }}>✅ Pass / Fail Ratio</h2>
          {summary.total_grades === 0 ? (
            <p className="empty">No data yet.</p>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%" cy="50%"
                  outerRadius={90}
                  dataKey="value"
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  labelLine={false}
                >
                  {pieData.map((_, i) => (
                    <Cell key={i} fill={i === 0 ? '#22c55e' : '#ef4444'} />
                  ))}
                </Pie>
                <Legend wrapperStyle={{ color: '#94a3b8' }} />
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
                />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Top Students */}
      <div className="card">
        <h2 style={{ marginBottom: 16 }}>🏆 Top 10 Students by Average Score</h2>
        {topStudents.length === 0 ? (
          <p className="empty">No grade data yet.</p>
        ) : (
          <>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={topStudents} margin={{ top: 5, right: 10, left: 0, bottom: 50 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} angle={-30} textAnchor="end" />
                <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8 }}
                  labelStyle={{ color: '#f1f5f9' }}
                />
                <Bar dataKey="average_score" radius={[4, 4, 0, 0]} name="Avg Score">
                  {topStudents.map((s, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <div className="table-wrap" style={{ marginTop: 20 }}>
              <table>
                <thead>
                  <tr><th>Rank</th><th>Name</th><th>Course</th><th>Avg Score</th><th>Total Grades</th></tr>
                </thead>
                <tbody>
                  {topStudents.map((s, i) => (
                    <tr key={s.id}>
                      <td>{i + 1}</td>
                      <td>{s.name}</td>
                      <td>{s.course}</td>
                      <td>
                        <span className={`badge ${s.average_score >= 70 ? 'badge-green' : s.average_score >= 50 ? 'badge-warn' : 'badge-red'}`}>
                          {s.average_score}%
                        </span>
                      </td>
                      <td>{s.total_grades}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
