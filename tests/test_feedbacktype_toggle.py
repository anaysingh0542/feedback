#!/usr/bin/env python3

import pytest
from playwright.async_api import async_playwright, expect
import asyncio
import sys
import os
import re

# Add the tests directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/tests')

from test_base import BasePlaywrightTest

class TestFeedbackTypeToggle(BasePlaywrightTest):
    """Test the new feedback type toggle functionality"""

    @pytest.mark.asyncio
    async def test_feedbacktype_toggle_exists(self):
        """Test that feedback type toggle buttons exist and work"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            await self.wait_for_app_ready(page)

            # Check that toggle buttons exist
            end_user_toggle = page.locator("#endUserToggle")
            le_user_toggle = page.locator("#leUserToggle")

            await expect(end_user_toggle).to_be_visible()
            await expect(le_user_toggle).to_be_visible()

            # Check initial state (End User should be active)
            await expect(end_user_toggle).to_have_class(re.compile(r'active'))

            # Test clicking LE User toggle
            await le_user_toggle.click()
            await expect(le_user_toggle).to_have_class(re.compile(r'active'))
            await expect(end_user_toggle).not_to_have_class(re.compile(r'active'))

            # Check that total entries label changes
            total_entries = page.locator("#totalEntries")
            total_text = await total_entries.text_content()

            print(f"LE User total entries: {total_text}")
            assert "LE User" in total_text

            # Switch back to End User
            await end_user_toggle.click()
            await expect(end_user_toggle).to_have_class(re.compile(r'active'))
            await expect(le_user_toggle).not_to_have_class(re.compile(r'active'))

            # Check total entries changes back
            total_text = await total_entries.text_content()
            print(f"End User total entries: {total_text}")
            assert "End User" in total_text

            await context.close()
            await browser.close()

    @pytest.mark.asyncio
    async def test_different_metrics_by_feedback_type(self):
        """Test that metrics are different between End User and LE User feedback"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            await self.wait_for_app_ready(page)

            # Get End User metrics
            await page.locator("#endUserToggle").click()
            await page.wait_for_timeout(1000)  # Wait for calculation

            end_user_total = await page.locator("#totalEntries").text_content()
            end_user_metric1 = await page.locator("#falsePositiveRate").text_content()

            print(f"End User - Total: {end_user_total}, Metric1: {end_user_metric1}")

            # Get LE User metrics
            await page.locator("#leUserToggle").click()
            await page.wait_for_timeout(1000)  # Wait for calculation

            le_user_total = await page.locator("#totalEntries").text_content()
            le_user_metric1 = await page.locator("#falsePositiveRate").text_content()

            print(f"LE User - Total: {le_user_total}, Metric1: {le_user_metric1}")

            # Verify totals are different (should be roughly half each)
            assert end_user_total != le_user_total
            assert "End User" in end_user_total
            assert "LE User" in le_user_total

            # Extract numbers for comparison
            end_user_count = int(end_user_total.split()[0])
            le_user_count = int(le_user_total.split()[0])

            print(f"End User count: {end_user_count}, LE User count: {le_user_count}")

            # Should have roughly equal counts (we split them 50/50)
            assert abs(end_user_count - le_user_count) < 100  # Allow some variance

            await context.close()
            await browser.close()

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])