export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, '') || 'http://localhost:8000';

const TOKEN_KEY = 'civicease_token';

export function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string | null) {
  if (typeof window === 'undefined') return;
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

export class ApiClientError extends Error {
  code: string;
  status: number;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export interface ApiEnvelope<T> {
  ok: boolean;
  data: T;
  error: { code: string; message: string } | null;
}

export async function apiFetch<T = any>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers || {});
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  const isFormData =
    typeof FormData !== 'undefined' && options.body instanceof FormData;
  if (!isFormData && options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  const contentType = res.headers.get('content-type') || '';
  if (!contentType.includes('application/json')) {
    if (!res.ok) {
      throw new ApiClientError(res.status, 'HTTP_ERROR', `Request failed (${res.status})`);
    }
    return (await res.blob()) as unknown as T;
  }

  const json: ApiEnvelope<T> = await res.json();
  if (!res.ok || !json.ok) {
    const err = json.error || { code: 'HTTP_ERROR', message: `Request failed (${res.status})` };
    throw new ApiClientError(res.status, err.code, err.message);
  }
  return json.data;
}

// --- Shared Domain Types (from API_CONTRACT.md) ---
export type Severity = 'blocking' | 'warning' | 'passed' | 'unknown';

export interface Finding {
  code: string;
  severity: Severity;
  message: string;
  fix: string;
  doc_id?: string;
}

export interface Criterion {
  id: string;
  label: string;
  status: 'met' | 'unknown' | 'not_met';
}

export interface SchemeCard {
  scheme_id?: string;
  id?: string;
  name: string;
  pack?: string;
  benefit: string;
  state?: string;
  deadline: string | null;
  source_url: string;
  last_verified: string | null;
  verification_status: 'verified' | 'unverified_seed';
  overall?: string;
  criteria?: Criterion[];
  preliminary_estimate?: boolean;
  explanation?: string;
  required_documents?: string[];
  match_score?: number;
}

export interface ReadinessReport {
  blocking: Finding[];
  warning: Finding[];
  passed: Finding[];
  unknown: Finding[];
  ready: boolean;
  disclaimer: string;
}

export interface DocumentItem {
  id: string;
  filename: string;
  mime: string;
  size: number;
  sha256: string;
  doc_type: string;
  id_masked?: string | null;
  quality?: string | null;
  confidence?: number | null;
  field_confidence?: Record<string, number>;
  human_review?: boolean;
  review_note?: string | null;
  audited: boolean;
  expires_at: string;
  fields?: Record<string, any>;
  findings?: Finding[];
}

export interface ApplicationItem {
  id: string;
  scheme_id: string;
  status: string;
  readiness: ReadinessReport | null;
  form: Record<string, any> | null;
  form_hash: string | null;
  notes: string | null;
  gates: {
    '1_profile_consent': boolean;
    '2_document_consent': boolean;
    '3_readiness_approved': boolean;
    '4_login_otp_captcha_done_by_citizen': boolean;
    '5_final_submit_by_citizen': boolean;
  };
  timeline: string[];
}

// --- Endpoint helpers ---
export const api = {
  health: () => apiFetch<{ status: string; mock_llm: boolean }>('/health'),

  // Step 1: Auth
  register: (email: string, password: string) =>
    apiFetch<{ access_token: string; token_type: string; role: string }>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  login: (email: string, password: string) =>
    apiFetch<{ access_token: string; token_type: string; role: string }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  me: () => apiFetch<{ id: string; email: string; role: string; has_pin: boolean }>('/auth/me'),
  setPin: (pin: string) => apiFetch<{ has_pin: boolean }>('/auth/pin', { method: 'PUT', body: JSON.stringify({ pin }) }),
  verifyPin: (pin: string) => apiFetch<{ unlocked: boolean }>('/auth/pin/verify', { method: 'POST', body: JSON.stringify({ pin }) }),
  exportMe: () => apiFetch<any>('/me/export'),
  deleteMe: () => apiFetch<{ deleted: boolean }>('/me', { method: 'DELETE' }),

  // Step 2 & 4: Consents (Gate 1 & Gate 2)
  getConsents: () => apiFetch<{ profile: boolean; document_use: boolean }>('/consents'),
  setConsent: (kind: 'profile' | 'document_use', granted: boolean) =>
    apiFetch<{ kind: string; granted: boolean; data_removed: boolean }>('/consents', {
      method: 'POST',
      body: JSON.stringify({ kind, granted }),
    }),

  // Step 2: Profile
  getProfile: () => apiFetch<Record<string, any>>('/profile'),
  putProfile: (profile: Record<string, any>) =>
    apiFetch<Record<string, any>>('/profile', { method: 'PUT', body: JSON.stringify(profile) }),
  profileNext: () => apiFetch<any>('/agents/profile/next'),
  profileAnswer: (field: string, answer: string) =>
    apiFetch<any>('/agents/profile/answer', { method: 'POST', body: JSON.stringify({ field, answer }) }),

  // Step 3: Schemes & Discovery
  listSchemes: (params?: { state?: string; pack?: string; q?: string }) => {
    const qs = new URLSearchParams();
    if (params?.state) qs.set('state', params.state);
    if (params?.pack) qs.set('pack', params.pack);
    if (params?.q) qs.set('q', params.q);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return apiFetch<{ results: SchemeCard[]; note?: string }>(`/schemes${suffix}`);
  },
  getScheme: (schemeId: string) => apiFetch<SchemeCard>(`/schemes/${encodeURIComponent(schemeId)}`),
  discover: () => apiFetch<{ schemes: SchemeCard[] }>('/agents/discover'),
  checkEligibility: (schemeId: string) => apiFetch<SchemeCard>(`/agents/eligibility/${schemeId}`),

  // AI Chat Orchestrator & Voice
  chat: (message: string, language: string) =>
    apiFetch<{ task: any; result: any }>('/agents/chat', {
      method: 'POST',
      body: JSON.stringify({ message, language }),
    }),
  transcribe: (audioBlob: Blob, language: string) => {
    const fd = new FormData();
    fd.append('audio', audioBlob, 'voice.webm');
    fd.append('language', language);
    return apiFetch<{ text: string; language: string }>('/voice/transcribe', {
      method: 'POST',
      body: fd,
    });
  },
  speak: (text: string, language: string) =>
    apiFetch<Blob>('/voice/speak', {
      method: 'POST',
      body: JSON.stringify({ text, language }),
    }),

  // Step 4 & 5: Documents & Audit
  uploadDocument: (file: File) => {
    const fd = new FormData();
    fd.append('file', file);
    return apiFetch<DocumentItem>('/documents', { method: 'POST', body: fd });
  },
  listDocuments: () => apiFetch<DocumentItem[]>('/documents'),
  getDocument: (id: string) => apiFetch<DocumentItem>(`/documents/${id}`),
  auditDocument: (id: string) => apiFetch<any>(`/documents/${id}/audit`, { method: 'POST' }),
  confirmDocumentField: (id: string, field: string, value: string) =>
    apiFetch<any>(`/documents/${id}/confirm-field`, {
      method: 'POST',
      body: JSON.stringify({ field, value }),
    }),
  askHumanReview: (id: string) => apiFetch<any>(`/documents/${id}/ask-human`, { method: 'POST' }),
  deleteDocument: (id: string) => apiFetch<{ deleted: boolean }>(`/documents/${id}`, { method: 'DELETE' }),

  // Step 5 & 6: Applications & Gates 3, 4, 5
  createApplication: (schemeId: string) =>
    apiFetch<ApplicationItem>('/applications', { method: 'POST', body: JSON.stringify({ scheme_id: schemeId }) }),
  listApplications: () => apiFetch<ApplicationItem[]>('/applications'),
  getApplication: (id: string) => apiFetch<ApplicationItem>(`/applications/${id}`),
  computeReadiness: (id: string) => apiFetch<ReadinessReport>(`/applications/${id}/readiness`, { method: 'POST' }),
  approveGate3: (id: string) =>
    apiFetch<ApplicationItem>(`/applications/${id}/gates/3/approve`, {
      method: 'POST',
      body: JSON.stringify({ confirm: true }),
    }),
  prepareApplication: (id: string) => apiFetch<ApplicationItem>(`/applications/${id}/prepare`, { method: 'POST' }),
  patchApplicationForm: (id: string, fields: Record<string, any>) =>
    apiFetch<ApplicationItem>(`/applications/${id}/form`, {
      method: 'PATCH',
      body: JSON.stringify({ fields }),
    }),
  prefillApplication: (id: string) => apiFetch<any>(`/applications/${id}/prefill`, { method: 'POST' }),
  completeGate4: (id: string) =>
    apiFetch<ApplicationItem>(`/applications/${id}/gates/4/complete`, {
      method: 'POST',
      body: JSON.stringify({ confirm: true }),
    }),
  getApprovalToken: (id: string) =>
    apiFetch<{ approval_token: string; form_hash: string; expires_in_seconds: number }>(
      `/applications/${id}/approval-token`,
      { method: 'POST' }
    ),
  submitApplication: (id: string, approvalToken: string) =>
    apiFetch<ApplicationItem>(`/applications/${id}/submit`, {
      method: 'POST',
      body: JSON.stringify({ approval_token: approvalToken, confirm: true }),
    }),
  updateApplicationStatus: (id: string, status: string, note = '') =>
    apiFetch<ApplicationItem>(`/applications/${id}/status`, {
      method: 'POST',
      body: JSON.stringify({ status, note }),
    }),

  // Dashboard, Notifications, Audit & Telemetry
  dashboard: () => apiFetch<any>('/dashboard'),
  notifications: () => apiFetch<any>('/notifications'),
  auditVerify: () => apiFetch<{ ok: boolean; count: number }>('/audit/verify'),
  judgeTelemetry: () => apiFetch<any>('/judge/telemetry'),
};
