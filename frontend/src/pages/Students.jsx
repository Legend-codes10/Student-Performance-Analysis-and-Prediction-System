import { useEffect, useState } from 'react'
import { getStudents, createStudent, updateStudent, deleteStudent } from '../api'
import { Link } from 'react-router-dom'

const EMPTY_FORM = { name: '', email: '', age: '', gender: 'Male', course: '' }
const GENDERS = ['Male', 'Female', 'Other']

export default function Students() {
  const [students, setStudents] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [editing, setEditing] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = () =>
    getStudents()
      .then((r) => setStudents(r.data))
      .catch(() => setError('Could not load students.'))
      .finally(() => setLoading(false))

  useEffect(() => { load() }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const payload = { ...form, age: Number(form.age) }
      if (editing) {
        await updateStudent(editing, payload)
      } else {
        await createStudent(payload)
      }
      setForm(EMPTY_FORM)
      setEditing(null)
      setShowForm(false)
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Error saving student.')
    }
  }

  const handleEdit = (s) => {
    setForm({ name: s.name, email: s.email, age: s.age, gender: s.gender, course: s.course })
    setEditing(s.id)
    setShowForm(true)
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this student and all their grades?')) return
    await deleteStudent(id)
    load()
  }

  return (
    <div>
      <div className="section-header">
        <h1 className="page-title" style={{ marginBottom: 0 }}>Students</h1>
        <button className="btn btn-primary" onClick={() => { setShowForm(!showForm); setEditing(null); setForm(EMPTY_FORM) }}>
          {showForm ? 'Cancel' : '+ Add Student'}
        </button>
      </div>

      {error && <div className="error-box">{error}</div>}

      {showForm && (
        <div className="card">
          <h2 style={{ marginBottom: 16 }}>{editing ? 'Edit Student' : 'New Student'}</h2>
          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              {[
                { key: 'name', label: 'Full Name', type: 'text', placeholder: 'Jane Doe' },
                { key: 'email', label: 'Email', type: 'email', placeholder: 'jane@example.com' },
                { key: 'age', label: 'Age', type: 'number', placeholder: '20' },
                { key: 'course', label: 'Course', type: 'text', placeholder: 'Computer Science' },
              ].map((f) => (
                <div className="form-group" key={f.key}>
                  <label>{f.label}</label>
                  <input
                    type={f.type}
                    placeholder={f.placeholder}
                    value={form[f.key]}
                    onChange={(e) => setForm({ ...form, [f.key]: e.target.value })}
                    required
                  />
                </div>
              ))}
              <div className="form-group">
                <label>Gender</label>
                <select value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })}>
                  {GENDERS.map((g) => <option key={g}>{g}</option>)}
                </select>
              </div>
            </div>
            <button className="btn btn-primary" type="submit">
              {editing ? 'Update Student' : 'Add Student'}
            </button>
          </form>
        </div>
      )}

      <div className="card">
        {loading ? (
          <p className="empty">Loading…</p>
        ) : students.length === 0 ? (
          <p className="empty">No students yet. Add one above!</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th><th>Name</th><th>Email</th><th>Age</th><th>Gender</th><th>Course</th><th>Grades</th><th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {students.map((s) => (
                  <tr key={s.id}>
                    <td>{s.id}</td>
                    <td><Link to={`/students/${s.id}`}>{s.name}</Link></td>
                    <td>{s.email}</td>
                    <td>{s.age}</td>
                    <td>{s.gender}</td>
                    <td>{s.course}</td>
                    <td><span className="badge badge-blue">{s.grades?.length ?? 0}</span></td>
                    <td>
                      <div className="row-actions">
                        <button className="btn btn-ghost" onClick={() => handleEdit(s)}>Edit</button>
                        <button className="btn btn-danger" onClick={() => handleDelete(s.id)}>Delete</button>
                      </div>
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
