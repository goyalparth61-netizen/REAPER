from sqlalchemy.orm import Session

from app.models.repair import RepairJob
from app.models.repository import Repository
from app.schemas.dashboard import DashboardStatsResponse


class StatsService:
    def __init__(self, db: Session):
        self.db = db

    def get_stats(self, user_id: str) -> DashboardStatsResponse:
        repairs = self.db.query(RepairJob).filter(RepairJob.user_id == user_id)
        total_repairs = repairs.count()
        successful_repairs = repairs.filter(RepairJob.status == "COMPLETED").count()
        active_repairs = self.db.query(RepairJob).filter(
            RepairJob.user_id == user_id,
            RepairJob.status.in_(["RUNNING", "RECEIVED", "VALIDATING", "INVESTIGATING", "REPRODUCING", "DIAGNOSING", "PATCHING", "POLICY_CHECK", "TESTING", "RETRYING", "CREATING_PR"])
        ).count()
        
        total_repos = self.db.query(Repository).filter(Repository.user_id == user_id).count()

        success_rate = round((successful_repairs / total_repairs) * 100, 1) if total_repairs > 0 else 0.0

        completed_durations = self.db.query(RepairJob.created_at, RepairJob.completed_at).filter(
            RepairJob.user_id == user_id,
            RepairJob.completed_at.is_not(None)
        ).all()
        average_duration = round(sum((end - start).total_seconds() for start, end in completed_durations) / len(completed_durations), 1) if completed_durations else 0.0

        return DashboardStatsResponse(
            total_repairs=total_repairs,
            successful_repairs=successful_repairs,
            active_repairs=active_repairs,
            success_rate=success_rate,
            total_repositories=total_repos,
            average_repair_time_seconds=average_duration,
            security_score=0.0
        )
