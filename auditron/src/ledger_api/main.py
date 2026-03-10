from datetime import datetime, timedelta, timezone
from io import BytesIO

from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ledger_api.config import settings
from ledger_api.database import Base, engine, get_db
from ledger_api.demo import seed_demo_workspace
from ledger_api.models import ActionLog, Workspace
from ledger_api.schemas import (
    ActionLogCreate,
    ActionLogRead,
    ApprovalRequestResponse,
    ChartDataResponse,
    DemoBootstrapResponse,
    ExportResponse,
    IngestRequest,
    ReplayResponse,
    RollbackActionRequest,
    RollbackActionResponse,
    RollbackManifestEntry,
    RollbackManifestResponse,
    RollbackPlanResponse,
    StatsResponse,
    WorkspaceApiKeyCreate,
    WorkspaceApiKeyCreateResponse,
    WorkspaceApiKeyRead,
    WorkspaceCreate,
    WorkspaceRead,
    WorkspaceSelectionResponse,
)
from ledger_api.services import (
    ActionLogNotFoundError,
    RollbackNotSupportedError,
    WorkspaceApiKeyNotFoundError,
    WorkspaceNotFoundError,
    authenticate_workspace_api_key,
    build_rollback_plan,
    build_replay,
    create_rollback_stub,
    create_workspace_api_key,
    create_workspace,
    get_workspace_by_slug,
    list_rollback_manifest,
    list_workspace_api_keys,
    list_workspaces,
    list_actions,
    log_action,
    revoke_workspace_api_key,
)
from ledger_api.soc2.evidence import gather_evidence
from ledger_api.soc2.report import generate_report_pdf

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ledger API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def require_api_key(x_api_key: str = Header(...)) -> None:
    if x_api_key != settings.ledger_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")


def authorize_workspace_ingest(db: Session, workspace_slug: str, x_api_key: str) -> None:
    if x_api_key == settings.ledger_api_key:
        return
    if authenticate_workspace_api_key(db, workspace_slug, x_api_key):
        return
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    "/api/v1/workspaces",
    response_model=WorkspaceSelectionResponse,
    dependencies=[Depends(require_api_key)],
)
def list_workspaces_route(db: Session = Depends(get_db)) -> WorkspaceSelectionResponse:
    workspaces = list_workspaces(db)
    current_workspace_slug = workspaces[0].slug if workspaces else "acme"
    return WorkspaceSelectionResponse(
        current_workspace_slug=current_workspace_slug,
        workspaces=workspaces,
    )


@app.post("/api/v1/workspaces", response_model=WorkspaceRead, dependencies=[Depends(require_api_key)])
def create_workspace_route(workspace_in: WorkspaceCreate, db: Session = Depends(get_db)) -> WorkspaceRead:
    try:
        return create_workspace(db, workspace_in.slug, workspace_in.display_name)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Workspace already exists") from exc


@app.post(
    "/api/v1/workspaces/{workspace_slug}/actions",
    response_model=ActionLogRead,
    status_code=status.HTTP_201_CREATED,
)
def log_action_route(
    workspace_slug: str,
    action_in: ActionLogCreate,
    x_api_key: str = Header(...),
    db: Session = Depends(get_db),
) -> ActionLogRead:
    authorize_workspace_ingest(db, workspace_slug, x_api_key)
    try:
        return log_action(db, workspace_slug, action_in)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc


@app.post(
    "/api/v1/ingest",
    response_model=ActionLogRead,
    status_code=status.HTTP_201_CREATED,
)
def ingest_route(
    request: IngestRequest,
    x_api_key: str = Header(...),
    db: Session = Depends(get_db),
) -> ActionLogRead:
    authorize_workspace_ingest(db, request.workspace_slug, x_api_key)
    try:
        return log_action(db, request.workspace_slug, request.action)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc


@app.post(
    "/api/v1/webhooks/actions",
    response_model=ActionLogRead,
    status_code=status.HTTP_201_CREATED,
)
def webhook_route(
    request: IngestRequest,
    x_api_key: str = Header(...),
    db: Session = Depends(get_db),
) -> ActionLogRead:
    authorize_workspace_ingest(db, request.workspace_slug, x_api_key)
    try:
        return log_action(db, request.workspace_slug, request.action)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc


@app.get(
    "/api/v1/workspaces/{workspace_slug}/api-keys",
    response_model=list[WorkspaceApiKeyRead],
    dependencies=[Depends(require_api_key)],
)
def list_workspace_api_keys_route(
    workspace_slug: str,
    db: Session = Depends(get_db),
) -> list[WorkspaceApiKeyRead]:
    try:
        return list_workspace_api_keys(db, workspace_slug)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc


@app.post(
    "/api/v1/workspaces/{workspace_slug}/api-keys",
    response_model=WorkspaceApiKeyCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key)],
)
def create_workspace_api_key_route(
    workspace_slug: str,
    request: WorkspaceApiKeyCreate,
    db: Session = Depends(get_db),
) -> WorkspaceApiKeyCreateResponse:
    try:
        key, api_key = create_workspace_api_key(db, workspace_slug, request.name)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc

    return WorkspaceApiKeyCreateResponse(api_key=api_key, key=key)


@app.post(
    "/api/v1/workspaces/{workspace_slug}/api-keys/{key_id}/revoke",
    response_model=WorkspaceApiKeyRead,
    dependencies=[Depends(require_api_key)],
)
def revoke_workspace_api_key_route(
    workspace_slug: str,
    key_id: str,
    db: Session = Depends(get_db),
) -> WorkspaceApiKeyRead:
    try:
        return revoke_workspace_api_key(db, workspace_slug, key_id)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc
    except WorkspaceApiKeyNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found") from exc


@app.get(
    "/api/v1/workspaces/{workspace_slug}/actions",
    response_model=list[ActionLogRead],
    dependencies=[Depends(require_api_key)],
)
def list_actions_route(
    workspace_slug: str,
    agent_id: str | None = Query(default=None),
    action_type: str | None = Query(default=None),
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[ActionLogRead]:
    try:
        return list_actions(db, workspace_slug, agent_id=agent_id, action_type=action_type, from_time=from_time, to_time=to_time)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc


@app.get(
    "/api/v1/workspaces/{workspace_slug}/actions/export",
    response_model=ExportResponse,
    dependencies=[Depends(require_api_key)],
)
def export_actions_route(
    workspace_slug: str,
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ExportResponse:
    try:
        actions = list_actions(db, workspace_slug, from_time=from_time, to_time=to_time)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc

    return ExportResponse(
        workspace_slug=workspace_slug,
        exported_at=datetime.now(timezone.utc),
        action_count=len(actions),
        actions=actions,
    )


@app.get(
    "/api/v1/workspaces/{workspace_slug}/replay",
    response_model=ReplayResponse,
    dependencies=[Depends(require_api_key)],
)
def replay_route(
    workspace_slug: str,
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ReplayResponse:
    try:
        actions = list_actions(db, workspace_slug, from_time=from_time, to_time=to_time)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc

    return ReplayResponse(
        workspace_slug=workspace_slug,
        from_time=from_time,
        to_time=to_time,
        events=build_replay(actions),
    )


# ── SOC 2 Report Endpoints ──────────────────────────────────────────────


@app.get(
    "/api/v1/workspaces/{workspace_slug}/reports/soc2/preview",
    dependencies=[Depends(require_api_key)],
)
def preview_soc2_report(
    workspace_slug: str,
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gather_evidence(db, workspace_slug, from_time=from_time, to_time=to_time)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc


@app.post(
    "/api/v1/workspaces/{workspace_slug}/reports/soc2",
    dependencies=[Depends(require_api_key)],
)
def generate_soc2_report(
    workspace_slug: str,
    from_time: datetime | None = Query(default=None),
    to_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    try:
        evidence = gather_evidence(db, workspace_slug, from_time=from_time, to_time=to_time)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc

    pdf_bytes = generate_report_pdf(evidence)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"soc2_report_{workspace_slug}_{ts}.pdf"

    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ── Dashboard Stats ─────────────────────────────────────────────────────


@app.get(
    "/api/v1/workspaces/{workspace_slug}/stats",
    response_model=StatsResponse,
    dependencies=[Depends(require_api_key)],
)
def workspace_stats(
    workspace_slug: str,
    db: Session = Depends(get_db),
) -> StatsResponse:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    total_actions = db.scalar(
        select(func.count(ActionLog.id)).where(ActionLog.workspace_id == workspace.id)
    ) or 0
    unique_agents = db.scalar(
        select(func.count(func.distinct(ActionLog.agent_id))).where(
            ActionLog.workspace_id == workspace.id
        )
    ) or 0
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    actions_today = db.scalar(
        select(func.count(ActionLog.id)).where(
            ActionLog.workspace_id == workspace.id,
            ActionLog.created_at >= today_start,
        )
    ) or 0
    pending = db.scalar(
        select(func.count(ActionLog.id)).where(
            ActionLog.workspace_id == workspace.id,
            ActionLog.approval_status == "pending_approval",
        )
    ) or 0

    from ledger_api.integrity import verify_chain

    recent = list(
        db.scalars(
            select(ActionLog)
            .where(ActionLog.workspace_id == workspace.id)
            .order_by(ActionLog.created_at.asc())
            .limit(100)
        )
    )
    chain_entries = []
    for a in recent:
        payload = {
            "trace_id": a.trace_id,
            "parent_action_id": a.parent_action_id,
            "origin_instruction_id": a.origin_instruction_id,
            "agent_id": a.agent_id,
            "action_type": a.action_type,
            "action_target": a.action_target,
            "confidence_score": a.confidence_score,
            "business_rule": a.business_rule,
            "context": a.context,
            "output": a.output,
            "metadata": a.action_metadata,
            "reversible": a.reversible,
            "rollback_reference": a.rollback_reference,
            "approval_status": a.approval_status,
            "approval_actor": a.approval_actor,
            "approval_rationale": a.approval_rationale,
        }
        chain_entries.append({"payload": payload, "entry_hash": a.entry_hash, "signature": a.signature})

    chain_ok = verify_chain(settings.ledger_signing_secret, chain_entries) if chain_entries else True

    return StatsResponse(
        total_actions=total_actions,
        total_agents=unique_agents,
        actions_today=actions_today,
        pending_approvals=pending,
        chain_verified=chain_ok,
    )


# ── Chart Data ───────────────────────────────────────────────────────────


@app.get(
    "/api/v1/workspaces/{workspace_slug}/chart-data",
    response_model=ChartDataResponse,
    dependencies=[Depends(require_api_key)],
)
def chart_data(
    workspace_slug: str,
    days: int = Query(default=7, ge=1, le=90),
    db: Session = Depends(get_db),
) -> ChartDataResponse:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    # Daily activity counts
    rows = db.execute(
        select(
            func.date(ActionLog.created_at).label("day"),
            func.count(ActionLog.id).label("cnt"),
        )
        .where(ActionLog.workspace_id == workspace.id, ActionLog.created_at >= cutoff)
        .group_by(func.date(ActionLog.created_at))
        .order_by(func.date(ActionLog.created_at))
    ).all()
    daily = {r.day: r.cnt for r in rows}

    # Fill in missing days with zero
    daily_activity = []
    for i in range(days):
        d = (datetime.now(timezone.utc) - timedelta(days=days - 1 - i)).strftime("%Y-%m-%d")
        daily_activity.append({"date": d, "count": daily.get(d, 0)})

    # Action type breakdown (top 10)
    type_rows = db.execute(
        select(
            ActionLog.action_type,
            func.count(ActionLog.id).label("cnt"),
        )
        .where(ActionLog.workspace_id == workspace.id, ActionLog.created_at >= cutoff)
        .group_by(ActionLog.action_type)
        .order_by(func.count(ActionLog.id).desc())
        .limit(10)
    ).all()
    action_types = [{"action_type": r.action_type, "count": r.cnt} for r in type_rows]

    # Agent breakdown
    agent_rows = db.execute(
        select(
            ActionLog.agent_id,
            func.count(ActionLog.id).label("cnt"),
        )
        .where(ActionLog.workspace_id == workspace.id, ActionLog.created_at >= cutoff)
        .group_by(ActionLog.agent_id)
        .order_by(func.count(ActionLog.id).desc())
    ).all()
    agents = [{"agent_id": r.agent_id, "count": r.cnt} for r in agent_rows]

    return ChartDataResponse(
        daily_activity=daily_activity,
        action_types=action_types,
        agents=agents,
    )


@app.post(
    "/api/v1/demo/bootstrap",
    response_model=DemoBootstrapResponse,
    dependencies=[Depends(require_api_key)],
)
def bootstrap_demo_data(db: Session = Depends(get_db)) -> DemoBootstrapResponse:
    return DemoBootstrapResponse(**seed_demo_workspace(db))


@app.get(
    "/api/v1/workspaces/{workspace_slug}/rollback-manifest",
    response_model=RollbackManifestResponse,
    dependencies=[Depends(require_api_key)],
)
def rollback_manifest_route(
    workspace_slug: str,
    db: Session = Depends(get_db),
) -> RollbackManifestResponse:
    try:
        items = list_rollback_manifest(db, workspace_slug)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc

    return RollbackManifestResponse(
        workspace_slug=workspace_slug,
        reversible_count=len(items),
        items=[RollbackManifestEntry(**item) for item in items],
    )


@app.get(
    "/api/v1/workspaces/{workspace_slug}/actions/{action_id}/rollback-plan",
    response_model=RollbackPlanResponse,
    dependencies=[Depends(require_api_key)],
)
def rollback_plan_route(
    workspace_slug: str,
    action_id: str,
    db: Session = Depends(get_db),
) -> RollbackPlanResponse:
    try:
        plan = build_rollback_plan(db, workspace_slug, action_id)
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc
    except ActionLogNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found") from exc

    return RollbackPlanResponse(
        workspace_slug=workspace_slug,
        action=plan["action"],
        can_rollback=plan["can_rollback"],
        rollback_status=plan["rollback_status"],
        rollback_requires_approval=plan["rollback_requires_approval"],
        rollback_reference=plan["rollback_reference"],
        reason=plan["reason"],
        related_actions=plan["related_actions"],
    )


@app.post(
    "/api/v1/workspaces/{workspace_slug}/actions/{action_id}/rollback",
    response_model=RollbackActionResponse,
    dependencies=[Depends(require_api_key)],
)
def rollback_action_route(
    workspace_slug: str,
    action_id: str,
    request: RollbackActionRequest,
    db: Session = Depends(get_db),
) -> RollbackActionResponse:
    try:
        rollback_action, rollback_status = create_rollback_stub(
            db,
            workspace_slug,
            action_id,
            rationale=request.rationale,
        )
    except WorkspaceNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found") from exc
    except ActionLogNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found") from exc
    except RollbackNotSupportedError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Rollback not available") from exc

    message = (
        "Rollback request queued for approval."
        if rollback_status == "approval_pending"
        else "Rollback stub executed."
    )
    return RollbackActionResponse(
        action_id=action_id,
        rollback_action_id=rollback_action.id,
        rollback_status=rollback_status,
        message=message,
    )


# ── Slack Approval Endpoints ────────────────────────────────────────────


@app.post(
    "/api/v1/workspaces/{workspace_slug}/actions/{action_id}/request-approval",
    response_model=ApprovalRequestResponse,
    dependencies=[Depends(require_api_key)],
)
def request_approval(
    workspace_slug: str,
    action_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> ApprovalRequestResponse:
    workspace = get_workspace_by_slug(db, workspace_slug)
    if workspace is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    action = db.scalar(
        select(ActionLog).where(ActionLog.id == action_id, ActionLog.workspace_id == workspace.id)
    )
    if action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found")

    from ledger_api.slack.approval import send_approval_notification

    action_data = {
        "action_id": action.id,
        "agent_id": action.agent_id,
        "action_type": action.action_type,
        "action_target": action.action_target,
        "business_rule": action.business_rule,
    }
    background_tasks.add_task(send_approval_notification, action_data)

    return ApprovalRequestResponse(
        action_id=action_id,
        status="notification_sent",
        message="Approval request sent to Slack",
    )


@app.post("/api/v1/webhooks/slack/interactions")
async def slack_interaction_webhook(request: Request, db: Session = Depends(get_db)):
    """Handle Slack interactive message callbacks."""
    from ledger_api.slack.approval import parse_interaction_payload, verify_slack_signature

    body = await request.body()
    timestamp = request.headers.get("X-Slack-Request-Timestamp", "")
    signature = request.headers.get("X-Slack-Signature", "")

    if settings.slack_signing_secret and not verify_slack_signature(body, timestamp, signature):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Slack signature")

    form = await request.form()
    payload_str = form.get("payload", "")
    if not payload_str:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing payload")

    interaction = parse_interaction_payload(str(payload_str))
    original_action_id = interaction["value"].get("action_id")
    if not original_action_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing action_id")

    original_action = db.scalar(select(ActionLog).where(ActionLog.id == original_action_id))
    if original_action is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Original action not found")

    workspace = db.scalar(select(Workspace).where(Workspace.id == original_action.workspace_id))

    is_approved = interaction["action_id"] == "ledger_approve"
    decision_type = "approval.granted" if is_approved else "approval.denied"

    approval_action = ActionLogCreate(
        agent_id=f"slack:{interaction['user_name']}",
        action_type=decision_type,
        parent_action_id=original_action_id,
        context={
            "original_action_type": original_action.action_type,
            "original_agent_id": original_action.agent_id,
            "decision": "approved" if is_approved else "denied",
        },
        output={"slack_user": interaction["user_name"]},
        approval_status="approved" if is_approved else "denied",
        approval_actor=f"slack:{interaction['user_name']}",
        approval_rationale=f"{'Approved' if is_approved else 'Denied'} via Slack by {interaction['user_name']}",
    )

    log_action(db, workspace.slug, approval_action)
    return {"response_action": "clear"}
