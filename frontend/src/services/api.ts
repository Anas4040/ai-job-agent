const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

async function request(path: string, options: RequestInit = {}, token?: string) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

export function api(token: string) {
  return {
    signup: (email: string, password: string) =>
      request('/auth/signup', {
        method: 'POST',
        body: JSON.stringify({ email, password, full_name: 'Demo User' }),
      }),
    login: (email: string, password: string) =>
      request('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      }),
    getJobs: () => request('/jobs', {}, token),
    searchJobs: () => request('/jobs/search', { method: 'POST', body: JSON.stringify({}) }, token),
    analyzeJob: (jobId: number) => request(`/jobs/${jobId}/analyze`, { method: 'POST' }, token),
    tailorJob: (jobId: number) => request(`/jobs/${jobId}/tailor`, { method: 'POST' }, token),
    getStats: () => request('/dashboard/stats', {}, token),
  };
}

