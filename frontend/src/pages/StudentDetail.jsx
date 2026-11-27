import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getStudent, deleteStudent, createGrade, deleteGrade } from '../api'

const EMPTY_GRADE = { subject: '', score: '', semester: 'Semester 1' }
const SEMESTERS = ['Semester 1', 'Semester 2', 'Semester 3', 'Semester 4', 'Semester 5', 'Semester 6']

export default function StudentDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [student, setStudent] = useState(null)
  const [form, setForm] = useState(EMPTY_GRADE)
  const [showGradeForm, setShowGradeForm] = useState(false)
  const [error, setError] = useState('')

  const load = () =>
    getStudent(id)
      .then((r) => setStudent(r.data))
      .catch(() => setError('Student not found.'))

  useEffect(() => { load() }, [id])

  const handleAddGrade = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await createGrade({ ...form, score: Number(form.score), student_id: Number(id) })
      setForm(EMPTY_GRADE)
      setShowGradeForm(false)
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Error adding grade.')
    }
  }

  const handleDeleteGrade = async (gid) => {
    if (!window.confirm('Delete this grade?')) return
    await deleteGrade(gid)
    load()
  }

  const handleDeleteStudent = async () => {
    if (!window.confirm('Delete this student and all their grades?')) return
    await deleteStudent(id)
    navigate('/students')
  }

  if (error) return <div className="error-box">{error}</div>
  if (!student) return <p className="empty">Loading…</p>

  const avg =
    student.grades.length > 0
      ? (student.grades.reduce((a, g) => a + g.score, 0) / student.grades.length).toFixed(1)
      : 'N/A'

  return (
    <div>
      <div className="section-header">
        <h1 className="page-title" style={{ marginBottom: 0 }}>
          {student.name}
        </h1>
        <div className="row-actions">
          <button className="btn btn-danger" onClick={handleDeleteStudent}>Delete Student</button>
          <button className="btn btn-ghost" onClick={() => navigate('/students')}>← Back</button>
        </div>
      </div>

      <div className="stat-grid">
        {[
          { label: 'Email', value: student.email },
          { label: 'Age', value: student.age },
          { label: 'Gender', value: student.gender },
          { label: 'Course', value: student.course },
          { label: 'Average Score', value: avg !== 'N/A' ? `${avg}%` : 'N/A' },
        ].map((s) => (
          <div className="stat-card" key={s.label}>
            <div className="value" style={{ fontSize: '1.2rem' }}>{s.value}</div>
            <div className="label">{s.label}</div>
          </div>
        ))}
      </div>

      <div className="card">
        <div className="section-header">
          <h2>Grades</h2>
          <button className="btn btn-primary" onClick={() => setShowGradeForm(!showGradeForm)}>
            {showGradeForm ? 'Cancel' : '+ Add Grade'}
          </button>
        </div>

        {showGradeForm && (
          <form onSubmit={handleAddGrade} style={{ marginBottom: 20 }}>
            <div className="form-grid">
              <div className="form-group">
                <label>Subject</label>
                <input
                  type="text"
                  placeholder="Mathematics"
                  value={form.subject}
                  onChange={(e) => setForm({ ...form, subject: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Score (0–100)</label>
                <input
                  type="number"
                  min="0" max="100"
                  placeholder="85"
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
        )}

        {student.grades.length === 0 ? (
          <p className="empty">No grades yet.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Subject</th><th>Score</th><th>Grade</th><th>Semester</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {student.grades.map((g) => (
                  <tr key={g.id}>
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
                      <button className="btn btn-danger" onClick={() => handleDeleteGrade(g.id)}>Delete</button>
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
