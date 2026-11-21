from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import time
from typing import Dict, Any

from app.database.session import get_db
from app.repositories.repair_repo import RepairRepository
from app.core.config import settings
from app.integrations.gemini_service import gemini_service
from app.sandbox.docker_sandbox import sandbox
from app.models.repair import RepairJob

router = APIRouter(tags=["System"])


@router.get("/health")
@router.get("/system/health")
def health():
    return {
        "status": "healthy",
        "auth": "ready",
        "engine": "REAPER Autonomous Software Repair Engine",
        "version": settings.VERSION,
        "time": time.time()
    }


@router.get("/status")
def status_endpoint(db: Session = Depends(get_db)):
    active_count = db.query(RepairJob).filter(
        RepairJob.status.in_([
            "RECEIVED", "VALIDATING", "INVESTIGATING", "REPRODUCING",
            "DIAGNOSING", "PATCHING", "POLICY_CHECK", "TESTING", "RETRYING", "CREATING_PR"
        ])
    ).count()

    return {
        "agent": "REAPER",
        "state": "BUSY" if active_count > 0 else "IDLE",
        "active_tasks": active_count,
        "version": settings.VERSION
    }


@router.get("/system/status")
def system_status(db: Session = Depends(get_db)):
    return status_endpoint(db)


@router.get("/agents/status")
@router.get("/system/agents")
def agents_status(db: Session = Depends(get_db)):
    """
    Returns authentic live telemetry for all 5 canonical REAPER agents.
    """
    docker_ok = sandbox.is_docker_available()
    gemini_ok = gemini_service.is_available()
    active_job = db.query(RepairJob).filter(
        RepairJob.status.in_(["RECEIVED", "VALIDATING", "INVESTIGATING", "REPRODUCING", "DIAGNOSING", "PATCHING", "POLICY_CHECK", "TESTING", "RETRYING", "CREATING_PR"])
    ).order_by(RepairJob.updated_at.desc()).first()
    stage = active_job.current_stage if active_job else None

    def agent_state(enabled: bool, stage_name: str, blocked: bool = False) -> str:
        if not enabled:
            return "DISABLED"
        if blocked:
            return "BLOCKED"
        return "RUNNING" if stage == stage_name else "IDLE"

    return {
        "engine": "REAPER",
        "version": settings.VERSION,
        "provider": settings.AI_PRIMARY_PROVIDER,
        "model": settings.AI_MODEL,
        "ai_connected": gemini_ok,
        "docker_sandbox_available": docker_ok,
        "agents": {
            "detection_agent": {
                "name": "DetectionAgent",
                "role": "Failure Signal Identification & AST/Trace Frame Extraction",
                "status": agent_state(settings.ENABLE_DETECTION_AGENT, "INVESTIGATING"),
                "mode": "deterministic_ast"
            },
            "diagnosis_agent": {
                "name": "DiagnosisAgent",
                "role": "Root Cause Isolation & Cascading Failure Disambiguation",
                "status": agent_state(settings.ENABLE_DIAGNOSIS_AGENT, "DIAGNOSING"),
                "mode": "gemini_reasoning" if gemini_ok else "ast_heuristic"
            },
            "repair_agent": {
                "name": "RepairAgent",
                "role": "Surgical Unified Diff Synthesis & Patch Minimization",
                "status": agent_state(settings.ENABLE_REPAIR_AGENT, "PATCHING"),
                "mode": "gemini_synthesis" if gemini_ok else "targeted_template"
            },
            "verification_agent": {
                "name": "VerificationAgent",
                "role": "Hermetic Container Sandbox Verification & Regression Shield",
                "status": agent_state(settings.ENABLE_VERIFICATION_AGENT, "TESTING", blocked=not docker_ok),
                "mode": "docker_container" if docker_ok else "blocked_no_docker"
            },
            "reporting_agent": {
                "name": "ReportingAgent",
                "role": "Structured Telemetry, Audit Trails & Human PR Packaging",
                "status": agent_state(True, "REPORTING"),
                "mode": "persisted_audit"
            }
        }
    }
