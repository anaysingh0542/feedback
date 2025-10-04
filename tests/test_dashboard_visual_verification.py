#!/usr/bin/env python3
"""
Visual verification test for the feedback dashboard with real error data.
Takes screenshots and validates that the dashboard looks correct.
"""

import pytest
from playwright.async_api import async_playwright, expect, Page
import asyncio
import sys
import os
import re

# Add the tests directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/tests')
from test_base import BasePlaywrightTest

class TestDashboardVisualVerification(BasePlaywrightTest):
    """Visual verification tests for the dashboard"""

    FRONTEND_URL = "http://localhost:8003"

    @pytest.mark.asyncio
    async def test_dashboard_visual_with_real_data(self):
        """Take screenshots of both End User and LE User dashboards showing real metrics"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)  # Show browser for screenshots
            context = await browser.new_context(viewport={"width": 1920, "height": 1080})
            page = await context.new_page()

            try:
                await self.wait_for_app_ready(page)

                # Test End User Dashboard
                print("📸 Testing End User Dashboard...")
                await page.locator("#endUserToggle").click()
                await page.wait_for_timeout(3000)  # Wait for calculations

                # Verify we're on End User dashboard
                await expect(page.locator("#endUserToggle")).to_have_class(re.compile(r'active'))

                # Get metrics to verify they're not 0.0%
                metrics = await self.get_sample_metrics(page)
                print(f"📊 End User Metrics: {metrics}")

                # Take screenshot
                await page.screenshot(path="end_user_dashboard_with_real_data.png", full_page=True)
                print("✅ End User dashboard screenshot saved")

                # Test LE User Dashboard
                print("📸 Testing LE User Dashboard...")
                await page.locator("#leUserToggle").click()
                await page.wait_for_timeout(3000)  # Wait for calculations

                # Verify we're on LE User dashboard
                await expect(page.locator("#leUserToggle")).to_have_class(re.compile(r'active'))

                # Get metrics to verify they're different from End User
                le_metrics = await self.get_sample_metrics(page)
                print(f"📊 LE User Metrics: {le_metrics}")

                # Take screenshot
                await page.screenshot(path="le_user_dashboard_with_real_data.png", full_page=True)
                print("✅ LE User dashboard screenshot saved")

                # Verify metrics are different between types
                assert metrics != le_metrics, "Metrics should be different between End User and LE User"

                # Verify no metrics are 0.0%
                all_values = list(metrics.values()) + list(le_metrics.values())
                zero_count = sum(1 for value in all_values if value == "0.0%")
                print(f"📈 Zero metrics count: {zero_count} out of {len(all_values)} total")

                # Allow some metrics to be 0.0% but not all
                assert zero_count < len(all_values), "Not all metrics should be 0.0%"

                print("✅ Visual verification completed successfully!")

            finally:
                await context.close()
                await browser.close()

    async def get_sample_metrics(self, page: Page) -> dict:
        """Get a sample of key metrics for comparison"""
        return {
            'false_positive': await page.locator("#falsePositiveRate").text_content(),
            'false_negative': await page.locator("#falseNegativeRate").text_content(),
            'incorrect_summary': await page.locator("#incorrectSummaryRate").text_content(),
            'poor_summary': await page.locator("#poorSummaryRate").text_content()
        }

    async def wait_for_app_ready(self, page: Page, timeout: int = 30000) -> bool:
        """Wait for the dashboard to be fully loaded and ready"""
        try:
            print("🔄 Loading dashboard for visual verification...")
            async with page.expect_response(
                lambda response: "/api/feedback" in response.url and response.status == 200,
                timeout=timeout
            ) as response_info:
                await page.goto(self.FRONTEND_URL)

            response = await response_info.value
            print(f"✅ API responded with status {response.status}")

            await page.wait_for_selector("#dashboardContent:not(.hidden)", timeout=15000)
            await page.wait_for_selector("#loadingState", state="hidden", timeout=10000)
            await page.wait_for_timeout(2000)  # Extra time for calculations

            print("✅ Dashboard is ready for visual verification!")
            return True

        except Exception as e:
            print(f"❌ Dashboard failed to load: {e}")
            await page.screenshot(path="visual_test_failure.png")
            raise e

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])