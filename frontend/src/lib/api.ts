import type {
  ChatAssistResponse, DisputeOut, EvidenceOut, GrievanceListItem, GrievanceOut, MeResponse,
  OfficerDashboardOut, OrganizationBrief, PlatformStats, TransferChecklist, TransferOut,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    credentials: "include",
    headers: {
      ...(options.body && !(options.body instanceof FormData) ? { "Content-Type": "application/json" } : {}),
      ...(options.headers || {}),
    },
  });

  if (!res.ok) {
    let message = res.statusText;
    try {
      const data = await res.json();
      message = data.detail || message;
    } catch {
      // ignore parse failure, fall back to statusText
    }
    throw new ApiError(res.status, message);
  }

  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  demoLogin: (persona: string) =>
    request<MeResponse>("/api/auth/demo-login", { method: "POST", body: JSON.stringify({ persona }) }),
  requestOtp: (mobile: string) =>
    request<{ mobile: string; demo_otp: string; message: string }>("/api/auth/otp/request", {
      method: "POST", body: JSON.stringify({ mobile }),
    }),
  verifyOtp: (mobile: string, otp: string, name?: string) =>
    request<MeResponse>("/api/auth/otp/verify", { method: "POST", body: JSON.stringify({ mobile, otp, name }) }),
  logout: () => request<{ status: string }>("/api/auth/logout", { method: "POST" }),
  me: () => request<MeResponse>("/api/auth/me"),

  createGrievance: (payload: {
    citizen_text: string; original_language: string; input_mode: string;
    state?: string; district?: string; locality?: string; postal_code?: string; sensitive_mode: boolean;
  }) => request<GrievanceOut>("/api/grievances", { method: "POST", body: JSON.stringify(payload) }),
  listGrievances: () => request<GrievanceListItem[]>("/api/grievances"),
  getGrievance: (id: string) => request<GrievanceOut>(`/api/grievances/${id}`),
  getGrievanceByCode: (code: string) => request<GrievanceOut>(`/api/grievances/by-code/${code}`),
  getTimeline: (id: string) => request<import("./types").TimelineEventOut[]>(`/api/grievances/${id}/timeline`),
  disputeGrievance: (id: string, reason: string) =>
    request<DisputeOut>(`/api/grievances/${id}/dispute`, { method: "POST", body: JSON.stringify({ reason }) }),

  listEvidence: (grievanceId: string) => request<EvidenceOut[]>(`/api/grievances/${grievanceId}/evidence`),
  uploadEvidence: (grievanceId: string, file: File, description: string) => {
    const form = new FormData();
    form.append("file", file);
    form.append("description", description);
    return request<EvidenceOut>(`/api/grievances/${grievanceId}/evidence`, { method: "POST", body: form });
  },

  requestTransfer: (
    grievanceId: string, toOrgId: string, reason: string, checklist: TransferChecklist
  ) =>
    request<TransferOut>(`/api/grievances/${grievanceId}/transfer`, {
      method: "POST", body: JSON.stringify({ to_organization_id: toOrgId, reason, checklist }),
    }),
  listTransfers: (grievanceId: string) => request<TransferOut[]>(`/api/grievances/${grievanceId}/transfers`),

  officerDashboard: () => request<OfficerDashboardOut>("/api/officer/dashboard"),
  listOrganizations: () => request<OrganizationBrief[]>("/api/organizations"),

  chatAssist: (conversationText: string) =>
    request<ChatAssistResponse>("/api/chat/assist", { method: "POST", body: JSON.stringify({ conversation_text: conversationText }) }),
  getStats: () => request<PlatformStats>("/api/stats"),
};
