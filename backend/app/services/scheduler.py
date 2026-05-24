import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.services.email import email_service

logger = logging.getLogger(__name__)


class SchedulerService:
    def __init__(self) -> None:
        self.scheduler = AsyncIOScheduler(timezone="Asia/Karachi")

    def start(self) -> None:
        if self.scheduler.running:
            return
        self.scheduler.add_job(self.search_new_jobs, "cron", hour=9, minute=0, id="daily-job-search", replace_existing=True)
        self.scheduler.add_job(self.reapply_filters, "cron", hour=9, minute=20, id="daily-filter-refresh", replace_existing=True)
        self.scheduler.add_job(
            self.send_email_notifications,
            "cron",
            hour=9,
            minute=40,
            id="daily-email-notifications",
            replace_existing=True,
        )
        self.scheduler.start()
        logger.info("Scheduler started")

    def shutdown(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown()

    async def search_new_jobs(self) -> None:
        logger.info("Scheduled daily job search triggered. Wire user-specific searches in worker deployment.")

    async def reapply_filters(self) -> None:
        logger.info("Scheduled filter refresh triggered. Recompute match thresholds in worker deployment.")

    async def send_email_notifications(self) -> None:
        await email_service.send_daily_digest("user@example.com", "Daily job digest", "New matching jobs are ready.")


scheduler = SchedulerService()
