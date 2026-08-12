async function request(path, options = {}) {
  const response = await fetch(path, options)
  const contentType = response.headers.get('content-type') || ''
  const body = contentType.includes('application/json') ? await response.json() : null

  if (!response.ok) {
    const message = body?.detail
    if (Array.isArray(message)) {
      throw new Error(message[0]?.msg || '요청을 처리하지 못했습니다.')
    }
    throw new Error(message || '요청을 처리하지 못했습니다.')
  }
  return body
}

const jsonOptions = (method, body) => ({
  method,
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export const api = {
  listAnalysisTypes: () => request('/api/analysis-types'),
  createAnalysisType: (payload) => request('/api/analysis-types', jsonOptions('POST', payload)),
  updateAnalysisType: (id, payload) => request(`/api/analysis-types/${id}`, jsonOptions('PUT', payload)),
  deleteAnalysisType: (id) => request(`/api/analysis-types/${id}`, { method: 'DELETE' }),
  listReports: (analysisTypeId) => request(`/api/reports?analysis_type_id=${analysisTypeId}`),
  createReport: (payload) => request('/api/reports', jsonOptions('POST', payload)),
  deleteReport: (jobId) => request(`/api/reports/${jobId}`, { method: 'DELETE' }),
  uploadFile: (jobId, kind, file) => {
    const form = new FormData()
    form.append('file', file)
    return request(`/api/reports/${jobId}/files/${kind}`, { method: 'POST', body: form })
  },
}
