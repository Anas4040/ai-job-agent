import logging

from playwright.async_api import async_playwright
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.application import Application

logger = logging.getLogger(__name__)


class ApplicationBot:
    async def submit(self, session: AsyncSession, application: Application) -> None:
        await session.refresh(application, attribute_names=["job", "tailored_document"])
        if application.job is None:
            raise ValueError("Application has no job")
        logger.info("Opening application page for job_id=%s", application.job_id)
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto(application.job.apply_link, wait_until="domcontentloaded", timeout=30000)
            await self._fill_common_fields(page)
            await browser.close()

    async def _fill_common_fields(self, page) -> None:
        fields = {
            "input[name='full_name'], input[name='name']": "Your Name",
            "input[type='email']": "you@example.com",
            "input[name='phone'], input[type='tel']": "+920000000000",
        }
        for selector, value in fields.items():
            locator = page.locator(selector).first
            if await locator.count():
                await locator.fill(value)
        # Keep final submit disabled for safety. Add per-site adapters after manual review.


application_bot = ApplicationBot()

