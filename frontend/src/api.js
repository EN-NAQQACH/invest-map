const API_BASE = '/api';

export const getStoredToken = () => localStorage.getItem('investmap_token');
export const setStoredToken = (token) => {
  if (token) localStorage.setItem('investmap_token', token);
  else localStorage.removeItem('investmap_token');
};

const getHeaders = (isJson = true) => {
  const token = getStoredToken();
  const headers = {};
  if (isJson) headers['Content-Type'] = 'application/json';
  if (token) headers['Authorization'] = `Bearer ${token}`;
  return headers;
};

async function handleResponse(res) {
  if (!res.ok) {
    let errorDetail = 'Une erreur est survenue';
    try {
      const data = await res.json();
      errorDetail = data.detail || errorDetail;
    } catch (_) {}
    throw new Error(errorDetail);
  }
  return res.json();
}

export const api = {
  // Auth
  register: async (userData) => {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userData)
    });
    const data = await handleResponse(res);
    setStoredToken(data.access_token);
    return data;
  },

  login: async (email, password = "") => {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await handleResponse(res);
    setStoredToken(data.access_token);
    return data;
  },

  logout: () => {
    setStoredToken(null);
  },

  switchDemoUser: async (email) => {
    const res = await fetch(`${API_BASE}/auth/switch-demo-user`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email })
    });
    const data = await handleResponse(res);
    setStoredToken(data.access_token);
    return data;
  },

  getMe: async () => {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  getDemoProfiles: async () => {
    const res = await fetch(`${API_BASE}/auth/demo-profiles`);
    return handleResponse(res);
  },

  resetDemo: async () => {
    const res = await fetch(`${API_BASE}/demo/reset`, { method: 'POST' });
    return handleResponse(res);
  },

  // Projects
  getProjects: async (filters = {}) => {
    const query = new URLSearchParams();
    if (filters.region) query.append('region', filters.region);
    if (filters.sector) query.append('sector', filters.sector);
    if (filters.stage) query.append('stage', filters.stage);
    if (filters.min_amount) query.append('min_amount', filters.min_amount);
    if (filters.max_amount) query.append('max_amount', filters.max_amount);

    const res = await fetch(`${API_BASE}/projects?${query.toString()}`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  getProject: async (id) => {
    const res = await fetch(`${API_BASE}/projects/${id}`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  createProject: async (projectData) => {
    const res = await fetch(`${API_BASE}/projects`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(projectData)
    });
    return handleResponse(res);
  },

  updateProjectVersion: async (id, versionData) => {
    const res = await fetch(`${API_BASE}/projects/${id}/version`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(versionData)
    });
    return handleResponse(res);
  },

  submitProject: async (id) => {
    const res = await fetch(`${API_BASE}/projects/${id}/submit`, {
      method: 'POST',
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  // Documents
  documentLink: async (docId) => {
    const res = await fetch(`${API_BASE}/documents/${docId}/signed-link`, { headers: getHeaders(false) });
    return (await handleResponse(res)).download_url;
  },

  uploadDocument: async (projectId, file) => {
    const formData = new FormData();
    formData.append('project_id', projectId);
    formData.append('file', file);

    const res = await fetch(`${API_BASE}/documents/upload`, {
      method: 'POST',
      headers: getHeaders(false),
      body: formData
    });
    return handleResponse(res);
  },

  reprocessDocument: async (docId) => {
    const res = await fetch(`${API_BASE}/documents/${docId}/reprocess`, {
      method: 'POST',
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  // Reels
  getReelsFeed: async (filters = {}) => {
    const query = new URLSearchParams();
    if (filters.region) query.append('region', filters.region);
    if (filters.sector) query.append('sector', filters.sector);

    const res = await fetch(`${API_BASE}/reels/feed?${query.toString()}`);
    return handleResponse(res);
  },

  uploadReel: async (formData) => {
    const res = await fetch(`${API_BASE}/reels/upload`, {
      method: 'POST',
      headers: getHeaders(false),
      body: formData
    });
    return handleResponse(res);
  },

  submitReel: async (id) => {
    const res = await fetch(`${API_BASE}/reels/${id}/submit`, {
      method: 'POST',
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  withdrawReel: async (id) => {
    const res = await fetch(`${API_BASE}/reels/${id}/withdraw`, {
      method: 'POST',
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  // Assistant
  askAssistant: async (projectId, question) => {
    const res = await fetch(`${API_BASE}/assistant/ask`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ project_id: projectId, question })
    });
    return handleResponse(res);
  },

  getSampleQuestions: async (projectId) => {
    const res = await fetch(`${API_BASE}/assistant/sample-questions/${projectId}`);
    return handleResponse(res);
  },

  // Contact requests
  createContactRequest: async (projectId, message) => {
    const res = await fetch(`${API_BASE}/contact-requests`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ project_id: projectId, message })
    });
    return handleResponse(res);
  },

  getMyContactRequests: async () => {
    const res = await fetch(`${API_BASE}/contact-requests/my`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  respondContactRequest: async (requestId, status, response_message) => {
    const res = await fetch(`${API_BASE}/contact-requests/${requestId}/respond`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ status, response_message })
    });
    return handleResponse(res);
  },

  // Admin
  getAdminPendingProjects: async () => {
    const res = await fetch(`${API_BASE}/admin/pending-projects`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  reviewAdminProject: async (projectId, decision, admin_notes) => {
    const res = await fetch(`${API_BASE}/admin/projects/${projectId}/review`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ decision, admin_notes })
    });
    return handleResponse(res);
  },

  getAdminPendingReels: async () => {
    const res = await fetch(`${API_BASE}/admin/pending-reels`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  reviewAdminReel: async (reelId, decision, admin_notes) => {
    const res = await fetch(`${API_BASE}/admin/reels/${reelId}/review`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ decision, admin_notes })
    });
    return handleResponse(res);
  },

  getAdminInvestors: async () => {
    const res = await fetch(`${API_BASE}/admin/investors`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  },

  validateAdminInvestor: async (investorId, status, notes) => {
    const res = await fetch(`${API_BASE}/admin/investors/${investorId}/validate`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ status, notes })
    });
    return handleResponse(res);
  },

  manageAdminAuthorization: async (investorId, projectId, action, notes) => {
    const res = await fetch(`${API_BASE}/admin/authorizations`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ investor_id: investorId, project_id: projectId, action, notes })
    });
    return handleResponse(res);
  },

  getAdminAuditLogs: async () => {
    const res = await fetch(`${API_BASE}/admin/audit-logs`, {
      headers: getHeaders()
    });
    return handleResponse(res);
  }
};
