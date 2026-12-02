export interface DashboardSummary {
  total_projects: number;
  active_projects: number;
  completed_projects: number;
  delayed_projects: number;
  at_risk_projects: number;
  pending_approvals: number;
  open_defects: number;
  total_agent_runs: number;
}

export interface Project {
  id: string;
  organization_id: string;
  key: string;
  name: string;
  description: string | null;
  status: string;
  health_status: string;
  methodology_key: string;
  version: number;
  created_at: string;
}

export interface WorkflowStage {
  id: string;
  stage_key: string;
  name: string;
  sequence_order: number;
  status: string;
  approval_gate_required: boolean;
  assigned_roles: string[];
  assigned_agents: string[];
}

export interface ApprovalProposal {
  id: string;
  project_id: string;
  artifact_id: string;
  title: string;
  proposal_type: string;
  status: string;
  agent_key: string | null;
  model_name: string | null;
  rationale: string;
  diff: string;
  affected_artifact_ids: string[];
  version: number;
}

export interface TaskItem {
  id: string;
  code: string;
  title: string;
  task_type: string;
  priority: string;
  status: string;
  estimated_hours: number | null;
  version: number;
}

export interface ImpactArtifact {
  artifact_id: string;
  title: string;
  artifact_type: string;
  sdlc_phase: string;
  hop_distance: number;
  confidence: number;
  evidence_path: string[];
}

export interface ImpactReport {
  root_artifact_id: string;
  affected_phases: string[];
  impacted_count: number;
  impacted_artifacts: ImpactArtifact[];
}

export interface SpecialistAgent {
  key: string;
  name: string;
  sdlc_phase: string;
  target_artifact_type: string;
  requires_human_approval: boolean;
}
