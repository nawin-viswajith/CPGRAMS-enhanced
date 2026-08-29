export type UserRole = "CITIZEN" | "OFFICER" | "GRIEVANCE_OFFICER" | "SUPERVISOR" | "VERIFICATION_AGENT";

export interface ChatAssistResponse {
  category: string;
  category_label: string;
  confidence: number;
  missing_information: string[];
  ready_to_submit: boolean;
  reply: string;
}

export interface PlatformStats {
  total_grievances: number;
  resolved_grievances: number;
  organizations_count: number;
  officers_count: number;
  avg_resolution_hours: number | null;
}

export interface UserOut {
  id: string;
  role: UserRole;
  name: string;
  mobile: string | null;
  is_demo: boolean;
}

export interface MeResponse {
  user: UserOut;
  officer_id: string | null;
  organization_id: string | null;
  session_expires_in_seconds: number;
}

export interface OrganizationBrief {
  id: string;
  name: string;
  short_name: string | null;
  parent_organization_id: string | null;
  organization_type: string;
  level: string | null;
  official_website: string | null;
  source: string | null;
  synthetic: boolean;
}

export interface OfficerBrief {
  id: string;
  name: string;
  designation: string;
  role_type: string;
  organization_id: string;
}

export interface SeverityFactor {
  factor: string;
  points: number;
  description: string;
}

export interface GrievanceOut {
  id: string;
  code: string;
  citizen_text: string;
  original_language: string;
  input_mode: string;
  sensitive_mode: boolean;

  state: string | null;
  district: string | null;
  locality: string | null;

  category: string | null;
  sub_category: string | null;
  entities: string[];
  classification_confidence: number | null;
  classification_source: string;

  primary_organization: OrganizationBrief | null;
  supporting_organizations: OrganizationBrief[];
  responsibility_reason: string | null;
  responsibility_confident: boolean;
  required_evidence: string[];
  transfer_allowed: boolean;

  severity_score: number;
  severity_breakdown: SeverityFactor[];
  priority: "CRITICAL" | "HIGH" | "MEDIUM" | "NORMAL";

  sla_hours: number;
  deadline_at: string | null;
  sla_violated: boolean;
  time_remaining_seconds: number | null;

  assigned_officer: OfficerBrief | null;
  supervisor_officer: OfficerBrief | null;

  status: string;
  transfer_attempt_count: number;
  resolution_summary: string | null;

  parent_grievance_id: string | null;
  dependency_type: string | null;

  created_at: string;
  updated_at: string;
}

export interface GrievanceListItem {
  id: string;
  code: string;
  category: string | null;
  locality: string | null;
  severity_score: number;
  priority: string;
  status: string;
  deadline_at: string | null;
  sla_violated: boolean;
  created_at: string;
  primary_organization_name: string | null;
}

export interface TimelineEventOut {
  id: string;
  timestamp: string;
  actor_type: string;
  actor_name: string | null;
  action: string;
  description: string;
  reason: string | null;
  confidence: number | null;
  rule_source: string | null;
  human_override: boolean;
  icon: string;
}

export interface EvidenceReviewOut {
  id: string;
  valid: boolean;
  relevance_score: number;
  missing_requirements: string[];
  reason: string;
  confidence: number;
  source: string;
  created_at: string;
}

export interface EvidenceOut {
  id: string;
  grievance_id: string;
  file_name: string;
  file_type: string;
  description: string | null;
  created_at: string;
  latest_review: EvidenceReviewOut | null;
}

export interface TransferChecklist {
  current_org_confirmed_non_responsible: boolean;
  target_org_confirmed_responsible: boolean;
  jurisdiction_matches: boolean;
  reason_provided: boolean;
  supporting_evidence_provided: boolean;
}

export interface TransferOut {
  id: string;
  grievance_id: string;
  from_organization_id: string;
  to_organization_id: string;
  reason: string;
  status: "PENDING" | "APPROVED" | "BLOCKED";
  attempt_number: number;
  block_reason: string | null;
  ai_result: { approved: boolean; reason: string; missing_requirements: string[] };
  created_at: string;
  decided_at: string | null;
}

export interface DisputeOut {
  id: string;
  grievance_id: string;
  reason: string;
  status: string;
  decision_reason: string | null;
  created_at: string;
  resolved_at: string | null;
}

export interface OfficerDashboardOut {
  critical: number;
  due_today: number;
  overdue: number;
  transfer_requests: number;
  evidence_awaiting_review: number;
  disputes_open: number;
  cases: GrievanceListItem[];
}
