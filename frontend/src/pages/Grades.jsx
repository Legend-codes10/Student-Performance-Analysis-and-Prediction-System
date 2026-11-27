import { useEffect, useState } from 'react'
import { getGrades, getStudents, createGrade, deleteGrade } from '../api'

const EMPTY_FORM = { student_id: '', subject: '', score: '', semester: 'Semester 1' }
const SEMESTERS = ['Semester 1', 'Semester 2', 'Semester 3', 'Semester 4', 'Semester 5', 'Semester 6']

export default function Grades() {
  const [grades, setGrades] = useState([])
  const [students, setStudents] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [showForm, setShowForm] = useState(false)
  const [filterStudent, setFilterStudent] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = () =>
    Promise.all([
      getGrades(filterStudent || undefined),
      getStudents(),
    ])
      .then(([g, s]) => { setGrades(g.data); setStudents(s.data) })
      .catch(() => setError('Could not load data.'))
      .finally(() => setLoading(false))

  useEffect(() => { load() }, [filterStudent])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await createGrade({
        ...form,
        student_id: Number(form.student_id),
        score: Number(form.score),
      })
      setForm(EMPTY_FORM)
      setShowForm(false)
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Error saving grade.')
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this grade?')) return
    await deleteGrade(id)
    load()
  }

  const studentName = (id) => students.find((s) => s.id === id)?.name ?? `#${id}`

  return (
    <div>
      <div className="section-header">
        <h1 className="page-title" style={{ marginBottom: 0 }}>Grades</h1>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : '+ Add Grade'}
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}

      {showForm && (
        <div className="card">
          <h2 style={{ marginBottom: 16 }}>New Grade</h2>
          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              <div className="form-group">
                <label>Student</label>
                <select
                  value={form.student_id}
                  onChange={(e) => setForm({ ...form, student_id: e.target.value })}
                  required
                >
                  <option value="">Select a student…</option>
                  {students.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Subject</label>
                <input
                  type="text" placeholder="Mathematics"
                  value={form.subject}
                  onChange={(e) => setForm({ ...form, subject: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Score (0–100)</label>
                <input
                  type="number" min="0" max="100" placeholder="85"
                  value={form.score}
                  onChange={(e) => setForm({ ...form, score: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Semester</label>
                <select value={form.semester} onChange={(e) => setForm({ ...form, semester: e.target.value })}>
                  {SEMESTERS.map((s) => <option key={s}>{s}</option>)}
                </select>
              </div>
            </div>
            <button className="btn btn-primary" type="submit">Save Grade</button>
          </form>
        </div>
      )}

      <div className="card">
        <div className="section-header">
          <h2>All Grades</h2>
          <div className="form-group" style={{ marginBottom: 0, minWidth: 200 }}>
            <select value={filterStudent} onChange={(e) => setFilterStudent(e.target.value)}>
              <option value="">All Students</option>
              {students.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </div>
        </div>

        {loading ? (
          <p className="empty">Loading…</p>
        ) : grades.length === 0 ? (
          <p className="empty">No grades found.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>ID</th><th>Student</th><th>Subject</th><th>Score</th><th>Grade</th><th>Semester</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {grades.map((g) => (
                  <tr key={g.id}>
                    <td>{g.id}</td>
                    <td>{studentName(g.student_id)}</td>
                    <td>{g.subject}</td>
                    <td>{g.score}%</td>
                    <td>
                      <span className={`badge ${
                        g.grade_letter?.startsWith('A') ? 'badge-green' :
                        g.grade_letter === 'B' || g.grade_letter === 'C' ? 'badge-blue' :
                        g.grade_letter === 'D' ? 'badge-warn' : 'badge-red'
                      }`}>{g.grade_letter}</span>
                    </td>
                    <td>{g.semester}</td>
                    <td>
                      <button className="btn btn-danger" onClick={() => handleDelete(g.id)}>Delete</button>
                    </td>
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
