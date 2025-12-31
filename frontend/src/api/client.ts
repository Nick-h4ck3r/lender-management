/**
 * API client for communicating with the backend
 */

const API_BASE = '/api';

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  });
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  
  if (response.status === 204) {
    return null as T;
  }
  
  return response.json();
}

// ============== Applications ==============

export const applicationsApi = {
  list: () => apiRequest<import('../types').ApplicationSummary[]>('/applications'),
  
  get: (id: string) => apiRequest<import('../types').Application>(`/applications/${id}`),
  
  create: (data: Omit<import('../types').Application, 'id' | 'status' | 'created_at' | 'updated_at'>) =>
    apiRequest<import('../types').Application>('/applications', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  
  update: (id: string, data: Partial<import('../types').Application>) =>
    apiRequest<import('../types').Application>(`/applications/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  
  delete: (id: string) =>
    apiRequest<null>(`/applications/${id}`, { method: 'DELETE' }),
  
  runMatching: (id: string) =>
    apiRequest<import('../types').MatchingResponse>(`/applications/${id}/match`, {
      method: 'POST',
    }),
  
  getResults: (id: string) =>
    apiRequest<import('../types').MatchingDetailResponse>(`/applications/${id}/results`),
};

// ============== Lenders ==============

export const lendersApi = {
  list: (activeOnly = false) =>
    apiRequest<import('../types').LenderSummary[]>(`/lenders?active_only=${activeOnly}`),
  
  get: (id: string) =>
    apiRequest<import('../types').Lender>(`/lenders/${id}`),
  
  create: (data: Omit<import('../types').Lender, 'id' | 'created_at' | 'updated_at'>) =>
    apiRequest<import('../types').Lender>('/lenders', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  
  update: (id: string, data: Partial<import('../types').Lender>) =>
    apiRequest<import('../types').Lender>(`/lenders/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  
  delete: (id: string) =>
    apiRequest<null>(`/lenders/${id}`, { method: 'DELETE' }),
  
  addProgram: (lenderId: string, data: Omit<import('../types').LenderProgram, 'id' | 'lender_id'>) =>
    apiRequest<import('../types').LenderProgram>(`/lenders/${lenderId}/programs`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
};

// ============== Programs ==============

export const programsApi = {
  get: (id: string) =>
    apiRequest<import('../types').LenderProgram>(`/programs/${id}`),
  
  update: (id: string, data: Partial<import('../types').LenderProgram>) =>
    apiRequest<import('../types').LenderProgram>(`/programs/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  
  delete: (id: string) =>
    apiRequest<null>(`/programs/${id}`, { method: 'DELETE' }),
  
  addCriterion: (programId: string, data: Omit<import('../types').ProgramCriterion, 'id' | 'program_id'>) =>
    apiRequest<import('../types').ProgramCriterion>(`/programs/${programId}/criteria`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
};

// ============== Criteria ==============

export const criteriaApi = {
  update: (id: string, data: Partial<import('../types').ProgramCriterion>) =>
    apiRequest<import('../types').ProgramCriterion>(`/criteria/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  
  delete: (id: string) =>
    apiRequest<null>(`/criteria/${id}`, { method: 'DELETE' }),
};
