export function formatDateTime(iso: string | null): string {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleString("en-IN", {
    day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit",
  });
}

export function formatCountdown(seconds: number | null): string {
  if (seconds === null) return "—";
  if (seconds <= 0) return "Overdue";
  const days = Math.floor(seconds / 86400);
  const hours = Math.floor((seconds % 86400) / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  if (days > 0) return `${days}d ${hours}h remaining`;
  if (hours > 0) return `${hours}h ${minutes}m remaining`;
  return `${minutes}m remaining`;
}

export const STATUS_LABELS: Record<string, string> = {
  SUBMITTED: "Submitted",
  CLASSIFYING: "Understanding your complaint",
  ROUTED: "Routed for manual verification",
  ASSIGNED: "Assigned",
  ACTION_PENDING: "Action pending",
  ACTION_IN_PROGRESS: "Action in progress",
  TRANSFER_REQUESTED: "Transfer requested",
  TRANSFER_BLOCKED: "Transfer blocked",
  EVIDENCE_SUBMITTED: "Evidence submitted",
  EVIDENCE_REVIEW: "Evidence under review",
  HITL_REVIEW: "Under independent review",
  RESOLUTION_PENDING: "Resolution pending",
  RESOLVED: "Resolved",
  DISPUTED: "Disputed by citizen",
  REOPENED: "Reopened",
  ESCALATED: "Escalated",
  CLOSED: "Closed",
  CLOSED_NOT_A_GRIEVANCE: "Closed — not accepted as a grievance",
};

export function statusLabel(status: string): string {
  return STATUS_LABELS[status] || status;
}

export const PRIORITY_STYLES: Record<string, string> = {
  CRITICAL: "bg-red-50 text-red-700 border-red-200",
  HIGH: "bg-orange-50 text-orange-700 border-orange-200",
  MEDIUM: "bg-amber-50 text-amber-700 border-amber-200",
  NORMAL: "bg-slate-100 text-slate-600 border-slate-200",
};

export const STATUS_STYLES: Record<string, string> = {
  SUBMITTED: "bg-slate-100 text-slate-700 border-slate-200",
  ROUTED: "bg-amber-50 text-amber-700 border-amber-200",
  ASSIGNED: "bg-blue-50 text-blue-700 border-blue-200",
  ACTION_PENDING: "bg-blue-50 text-blue-700 border-blue-200",
  ACTION_IN_PROGRESS: "bg-blue-50 text-blue-700 border-blue-200",
  TRANSFER_REQUESTED: "bg-amber-50 text-amber-700 border-amber-200",
  TRANSFER_BLOCKED: "bg-red-50 text-red-700 border-red-200",
  EVIDENCE_SUBMITTED: "bg-blue-50 text-blue-700 border-blue-200",
  EVIDENCE_REVIEW: "bg-amber-50 text-amber-700 border-amber-200",
  HITL_REVIEW: "bg-purple-50 text-purple-700 border-purple-200",
  RESOLUTION_PENDING: "bg-amber-50 text-amber-700 border-amber-200",
  RESOLVED: "bg-green-50 text-green-700 border-green-200",
  DISPUTED: "bg-red-50 text-red-700 border-red-200",
  REOPENED: "bg-orange-50 text-orange-700 border-orange-200",
  ESCALATED: "bg-purple-50 text-purple-700 border-purple-200",
  CLOSED: "bg-slate-100 text-slate-600 border-slate-200",
  CLOSED_NOT_A_GRIEVANCE: "bg-slate-100 text-slate-600 border-slate-200",
};

export function categoryLabel(category: string | null): string {
  if (!category) return "Uncategorised";
  return category
    .split("_")
    .map((w) => w.charAt(0) + w.slice(1).toLowerCase())
    .join(" ");
}
