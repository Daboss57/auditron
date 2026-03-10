from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class WorkspaceCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=100)
    display_name: str = Field(min_length=2, max_length=200)


class WorkspaceRead(BaseModel):
    id: str
    slug: str
    display_name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class WorkspaceApiKeyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class WorkspaceApiKeyRead(BaseModel):
    id: str
    workspace_id: str
    name: str
    key_prefix: str
    is_active: bool
    created_at: datetime
    last_used_at: datetime | None

    model_config = {"from_attributes": True}


class WorkspaceApiKeyCreateResponse(BaseModel):
    api_key: str
    key: WorkspaceApiKeyRead


class ActionLogCreate(BaseModel):
    trace_id: str | None = None
    parent_action_id: str | None = None
    origin_instruction_id: str | None = None
    agent_id: str
    action_type: str
    action_target: str | None = None
    confidence_score: str | None = None
    business_rule: str | None = None
    context: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    reversible: bool = False
    rollback_reference: str | None = None
    approval_status: str | None = None
    approval_actor: str | None = None
    approval_rationale: str | None = None


class ActionLogRead(BaseModel):
    id: str
    workspace_id: str
    trace_id: str | None
    parent_action_id: str | None
    origin_instruction_id: str | None
    agent_id: str
    action_type: str
    action_target: str | None
    confidence_score: str | None
    business_rule: str | None
    context: dict[str, Any]
    output: dict[str, Any]
    metadata: dict[str, Any] = Field(validation_alias="action_metadata")
    reversible: bool
    rollback_reference: str | None
    approval_status: str | None
    approval_actor: str | None
    approval_rationale: str | None
    previous_entry_hash: str | None
    entry_hash: str
    signature: str
    created_at: datetime

    model_config = {"from_attributes": True}


class IngestRequest(BaseModel):
    workspace_slug: str
    action: ActionLogCreate


class ReplayResponse(BaseModel):
    workspace_slug: str
    from_time: datetime | None
    to_time: datetime | None
    events: list[dict[str, Any]]


class ExportResponse(BaseModel):
    workspace_slug: str
    exported_at: datetime
    action_count: int
    actions: list[ActionLogRead]


class StatsResponse(BaseModel):
    total_actions: int
    total_agents: int
    actions_today: int
    pending_approvals: int
    chain_verified: bool


class ApprovalRequestResponse(BaseModel):
    action_id: str
    status: str
    message: str


class DailyCount(BaseModel):
    date: str
    count: int


class ActionTypeCount(BaseModel):
    action_type: str
    count: int


class AgentCount(BaseModel):
    agent_id: str
    count: int


class ChartDataResponse(BaseModel):
    daily_activity: list[DailyCount]
    action_types: list[ActionTypeCount]
    agents: list[AgentCount]


class DemoBootstrapResponse(BaseModel):
    workspace_slug: str
    workspace_created: bool
    seeded: bool
    action_count: int


class WorkspaceSelectionResponse(BaseModel):
    current_workspace_slug: str
    workspaces: list[WorkspaceRead]


class RollbackActionRequest(BaseModel):
    rationale: str | None = None


class RollbackManifestEntry(BaseModel):
    action_id: str
    created_at: datetime
    agent_id: str
    action_type: str
    action_target: str | None
    business_rule: str | None
    reversible: bool
    rollback_reference: str | None
    approval_status: str | None
    rollback_status: str
    rollback_requires_approval: bool
    latest_rollback_action_id: str | None = None
    latest_rollback_status: str | None = None


class RollbackManifestResponse(BaseModel):
    workspace_slug: str
    reversible_count: int
    items: list[RollbackManifestEntry]


class RollbackPlanResponse(BaseModel):
    workspace_slug: str
    action: ActionLogRead
    can_rollback: bool
    rollback_status: str
    rollback_requires_approval: bool
    rollback_reference: str | None
    reason: str
    related_actions: list[ActionLogRead]


class RollbackActionResponse(BaseModel):
    action_id: str
    rollback_action_id: str
    rollback_status: str
    message: str
