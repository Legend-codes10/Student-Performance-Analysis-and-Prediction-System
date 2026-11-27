import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// ─── Students ─────────────────────────────────────────────────────────────────
export const getStudents = () => api.get('/students/')
export const getStudent = (id) => api.get(`/students/${id}`)
export const createStudent = (data) => api.post('/students/', data)
export const updateStudent = (id, data) => api.put(`/students/${id}`, data)
export const deleteStudent = (id) => api.delete(`/students/${id}`)

// ─── Grades ───────────────────────────────────────────────────────────────────
export const getGrades = (studentId) =>
  api.get('/grades/', { params: studentId ? { student_id: studentId } : {} })
export const createGrade = (data) => api.post('/grades/', data)
export const updateGrade = (id, data) => api.put(`/grades/${id}`, data)
export const deleteGrade = (id) => api.delete(`/grades/${id}`)

// ─── Analytics ────────────────────────────────────────────────────────────────
export const getSummary = () => api.get('/analytics/summary')
export const getTopStudents = (limit = 5) =>
  api.get('/analytics/top-students', { params: { limit } })
export const getSubjectAverages = () => api.get('/analytics/subject-averages')

export default api
