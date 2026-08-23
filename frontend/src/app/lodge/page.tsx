import { ComplaintComposer } from "@/components/ComplaintComposer";

export default function LodgeGrievancePage() {
  return (
    <div className="mx-auto max-w-2xl">
      <nav className="mb-4 text-xs text-slate-400">Home / Lodge Public Grievance</nav>
      <ComplaintComposer />
    </div>
  );
}
