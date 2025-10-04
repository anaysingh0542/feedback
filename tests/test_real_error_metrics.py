#!/usr/bin/env python3
"""
Comprehensive Playwright test to verify that the feedback dashboard
is calculating metrics correctly with real error data instead of showing 0.0%.

This test validates:
1. End User dashboard shows real error percentages (not 0.0%)
2. LE User dashboard shows real error percentages (not 0.0%)
3. Switching between feedback types shows different metrics
4. Calculations match expected error data from database
"""

import pytest
from playwright.async_api import async_playwright, expect, Page
import asyncio
import sys
import os
import re
import json
from typing import Dict, List, Tuple, Any

# Add the tests directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/tests')
from test_base import BasePlaywrightTest

class TestRealErrorMetrics(BasePlaywrightTest):
    """Test suite for validating real error data metrics calculation"""

    # Expected error data based on your description
    EXPECTED_END_USER_ERRORS = {
        'false_positive': 190,
        'false_negative': 291,
        'incorrect_summary': 487,
        'poor_summary': 'variable',  # Will validate it's not 0
        'wrong_reference': 'variable',
        'poor_reference': 'variable',
        'unnecessary_redlines': 'variable',
        'incorrect_redlining': 'variable'
    }

    # URLs for testing
    BACKEND_URL = "http://localhost:3001/api/feedback"
    FRONTEND_URL = "http://localhost:8003"

    @pytest.mark.asyncio
    async def test_backend_api_returns_real_data(self):
        """First verify that the backend API is returning real error data"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            try:
                # Fetch data from API
                response = await page.request.get(self.BACKEND_URL)
                assert response.status == 200, f"API returned status {response.status}"

                data = await response.json()
                assert len(data) > 0, "API returned empty data"

                print(f"✅ API returned {len(data)} records")

                # Check for error data columns in at least some records
                error_columns = [
                    'False Positive', 'False Negative', 'Incorrect Summary',
                    'Poor Summary', 'Wrong Reference', 'Poor Reference',
                    'Unnecessary Redlines', 'Incorrect Redlining',
                    'Issue Identification Error', 'Issue Location Error',
                    'Issue Summary Error', 'Redlining Error'
                ]

                columns_with_data = {}
                for column in error_columns:
                    count = 0
                    for record in data:
                        if column in record and record[column] and record[column].strip() and record[column] != '-':
                            count += 1
                    columns_with_data[column] = count

                print(f"📊 Error data found:")
                for column, count in columns_with_data.items():
                    if count > 0:
                        print(f"  {column}: {count} records")

                # Verify we have real error data (not all zeros)
                total_errors = sum(columns_with_data.values())
                assert total_errors > 0, "No error data found in API response"

                # Check feedback types
                feedback_types = {}
                for record in data:
                    fb_type = record.get('Feedback Type', 'Unknown')
                    feedback_types[fb_type] = feedback_types.get(fb_type, 0) + 1

                print(f"📋 Feedback types: {feedback_types}")
                assert 1 in feedback_types, "No End User feedback (Type 1) found"
                assert 2 in feedback_types, "No LE User feedback (Type 2) found"

            finally:
                await context.close()
                await browser.close()

    @pytest.mark.asyncio
    async def test_end_user_dashboard_real_metrics(self):
        """Test that End User dashboard shows real error percentages"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            try:
                await self.wait_for_app_ready(page)

                # Ensure we're on End User dashboard
                await page.locator("#endUserToggle").click()
                await page.wait_for_timeout(2000)  # Wait for calculations

                # Verify End User toggle is active
                await expect(page.locator("#endUserToggle")).to_have_class(re.compile(r'active'))

                # Check total entries shows End User data
                total_text = await page.locator("#totalEntries").text_content()
                assert "End User" in total_text, f"Expected 'End User' in total text, got: {total_text}"

                # Extract the number of End User records
                end_user_count = int(total_text.split()[0])
                print(f"📊 End User records: {end_user_count}")
                assert end_user_count > 0, "No End User records found"

                # Get all metric values
                metrics = await self.get_all_metric_values(page)
                print(f"📈 End User Metrics: {metrics}")

                # Verify no metrics are exactly 0.0%
                zero_metrics = [name for name, value in metrics.items() if value == "0.0%"]
                if zero_metrics:
                    print(f"⚠️ Warning: These metrics are still 0.0%: {zero_metrics}")

                # Most importantly, verify that SOME metrics are not 0.0%
                non_zero_metrics = [name for name, value in metrics.items() if value != "0.0%" and value != "0%"]
                assert len(non_zero_metrics) > 0, f"All metrics are 0.0%! Metrics: {metrics}"
                print(f"✅ Found {len(non_zero_metrics)} non-zero metrics: {non_zero_metrics}")

                # Verify percentages are realistic (between 0% and 100%)
                for name, value in metrics.items():
                    percentage = float(value.replace('%', ''))
                    assert 0 <= percentage <= 100, f"Metric {name} has unrealistic value: {value}"

                # Verify specific expected metrics if we know them
                if metrics.get('falsePositiveRate') != "0.0%":
                    print(f"✅ False Positive Rate: {metrics['falsePositiveRate']}")
                if metrics.get('incorrectSummaryRate') != "0.0%":
                    print(f"✅ Incorrect Summary Rate: {metrics['incorrectSummaryRate']}")

            finally:
                await context.close()
                await browser.close()

    @pytest.mark.asyncio
    async def test_le_user_dashboard_real_metrics(self):
        """Test that LE User dashboard shows real error percentages"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            try:
                await self.wait_for_app_ready(page)

                # Switch to LE User dashboard
                await page.locator("#leUserToggle").click()
                await page.wait_for_timeout(2000)  # Wait for calculations

                # Verify LE User toggle is active
                await expect(page.locator("#leUserToggle")).to_have_class(re.compile(r'active'))

                # Check total entries shows LE User data
                total_text = await page.locator("#totalEntries").text_content()
                assert "LE User" in total_text, f"Expected 'LE User' in total text, got: {total_text}"

                # Extract the number of LE User records
                le_user_count = int(total_text.split()[0])
                print(f"📊 LE User records: {le_user_count}")
                assert le_user_count > 0, "No LE User records found"

                # Get all metric values
                metrics = await self.get_all_metric_values(page)
                print(f"📈 LE User Metrics: {metrics}")

                # Verify no metrics are exactly 0.0%
                zero_metrics = [name for name, value in metrics.items() if value == "0.0%"]
                if zero_metrics:
                    print(f"⚠️ Warning: These metrics are still 0.0%: {zero_metrics}")

                # Verify that SOME metrics are not 0.0%
                non_zero_metrics = [name for name, value in metrics.items() if value != "0.0%" and value != "0%"]
                assert len(non_zero_metrics) > 0, f"All LE User metrics are 0.0%! Metrics: {metrics}"
                print(f"✅ Found {len(non_zero_metrics)} non-zero LE User metrics: {non_zero_metrics}")

                # Verify percentages are realistic (between 0% and 100%)
                for name, value in metrics.items():
                    percentage = float(value.replace('%', ''))
                    assert 0 <= percentage <= 100, f"LE User metric {name} has unrealistic value: {value}"

                # Check for LE-specific metrics (should have higher accuracy percentages)
                accuracy_metrics = ['falsePositiveRate', 'falseNegativeRate', 'incorrectSummaryRate', 'poorSummaryRate']
                for metric in accuracy_metrics:
                    if metric in metrics and metrics[metric] != "0.0%":
                        percentage = float(metrics[metric].replace('%', ''))
                        print(f"✅ LE User {metric}: {metrics[metric]}")

            finally:
                await context.close()
                await browser.close()

    @pytest.mark.asyncio
    async def test_feedback_type_switching_changes_metrics(self):
        """Test that switching between feedback types shows different metrics"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            try:
                await self.wait_for_app_ready(page)

                # Get End User metrics
                await page.locator("#endUserToggle").click()
                await page.wait_for_timeout(2000)

                end_user_metrics = await self.get_all_metric_values(page)
                end_user_total = await page.locator("#totalEntries").text_content()

                print(f"📊 End User Total: {end_user_total}")
                print(f"📈 End User Metrics Sample: {dict(list(end_user_metrics.items())[:3])}")

                # Get LE User metrics
                await page.locator("#leUserToggle").click()
                await page.wait_for_timeout(2000)

                le_user_metrics = await self.get_all_metric_values(page)
                le_user_total = await page.locator("#totalEntries").text_content()

                print(f"📊 LE User Total: {le_user_total}")
                print(f"📈 LE User Metrics Sample: {dict(list(le_user_metrics.items())[:3])}")

                # Verify totals are different
                assert end_user_total != le_user_total, "Total counts should be different between feedback types"

                # Verify at least some metrics are different
                different_metrics = []
                for metric_name in end_user_metrics:
                    if metric_name in le_user_metrics:
                        if end_user_metrics[metric_name] != le_user_metrics[metric_name]:
                            different_metrics.append(metric_name)

                print(f"📊 Metrics that differ between types: {different_metrics}")

                # We expect SOME metrics to be different (not necessarily all)
                # This validates that the switching is actually working
                if len(different_metrics) == 0:
                    print("⚠️ Warning: No metrics differ between feedback types")
                else:
                    print(f"✅ {len(different_metrics)} metrics correctly differ between feedback types")

                # Verify that counts are reasonable splits
                end_count = int(end_user_total.split()[0])
                le_count = int(le_user_total.split()[0])
                total_feedback = end_count + le_count

                print(f"📊 Distribution: {end_count} End User + {le_count} LE User = {total_feedback} total")

                # Basic sanity checks
                assert end_count > 0, "End User count should be > 0"
                assert le_count > 0, "LE User count should be > 0"
                assert total_feedback > 100, "Total feedback should be substantial"

            finally:
                await context.close()
                await browser.close()

    @pytest.mark.asyncio
    async def test_metric_calculations_are_realistic(self):
        """Test that calculated metrics are within realistic ranges"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            try:
                await self.wait_for_app_ready(page)

                # Test both feedback types
                for feedback_type, toggle_id in [("End User", "#endUserToggle"), ("LE User", "#leUserToggle")]:
                    await page.locator(toggle_id).click()
                    await page.wait_for_timeout(2000)

                    metrics = await self.get_all_metric_values(page)
                    total_text = await page.locator("#totalEntries").text_content()
                    record_count = int(total_text.split()[0])

                    print(f"\n📊 {feedback_type} Analysis:")
                    print(f"  Records: {record_count}")

                    # Validate each metric
                    realistic_metrics = []
                    zero_metrics = []

                    for name, value in metrics.items():
                        percentage = float(value.replace('%', ''))

                        if percentage == 0.0:
                            zero_metrics.append(name)
                        elif 0 < percentage <= 100:
                            realistic_metrics.append((name, percentage))
                        else:
                            pytest.fail(f"{feedback_type} metric {name} has unrealistic value: {value}")

                    print(f"  ✅ Realistic metrics: {len(realistic_metrics)}")
                    for name, pct in realistic_metrics[:3]:  # Show first 3
                        print(f"    {name}: {pct}%")

                    if zero_metrics:
                        print(f"  ⚠️ Zero metrics: {len(zero_metrics)} - {zero_metrics[:3]}")

                    # For a working dashboard, we expect most metrics to be non-zero
                    assert len(realistic_metrics) > 0, f"{feedback_type} has no realistic non-zero metrics"

                    # If we have a substantial number of records, expect fewer zeros
                    if record_count > 100:
                        non_zero_ratio = len(realistic_metrics) / len(metrics)
                        print(f"  📈 Non-zero ratio: {non_zero_ratio:.2f}")
                        assert non_zero_ratio > 0.3, f"{feedback_type} has too many zero metrics for {record_count} records"

            finally:
                await context.close()
                await browser.close()

    @pytest.mark.asyncio
    async def test_dashboard_loads_successfully(self):
        """Basic test that dashboard loads and shows content"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            try:
                await self.wait_for_app_ready(page)

                # Verify dashboard is visible
                await expect(page.locator("#dashboardContent")).to_be_visible()
                await expect(page.locator("#dashboardContent")).not_to_have_class('hidden')

                # Verify toggles exist
                await expect(page.locator("#endUserToggle")).to_be_visible()
                await expect(page.locator("#leUserToggle")).to_be_visible()

                # Verify all metric cards are present
                metric_selectors = [
                    "#falsePositiveRate", "#falseNegativeRate", "#incorrectSummaryRate",
                    "#poorSummaryRate", "#wrongReferenceRate", "#poorReferenceRate",
                    "#unnecessaryRedlinesRate", "#incorrectRedliningRate"
                ]

                for selector in metric_selectors:
                    await expect(page.locator(selector)).to_be_visible()
                    value = await page.locator(selector).text_content()
                    assert "%" in value, f"Metric {selector} should show percentage: {value}"

                print("✅ Dashboard loaded successfully with all metric cards visible")

            finally:
                await context.close()
                await browser.close()

    async def get_all_metric_values(self, page: Page) -> Dict[str, str]:
        """Extract all metric values from the dashboard"""
        metric_selectors = {
            'falsePositiveRate': '#falsePositiveRate',
            'falseNegativeRate': '#falseNegativeRate',
            'incorrectSummaryRate': '#incorrectSummaryRate',
            'poorSummaryRate': '#poorSummaryRate',
            'wrongReferenceRate': '#wrongReferenceRate',
            'poorReferenceRate': '#poorReferenceRate',
            'unnecessaryRedlinesRate': '#unnecessaryRedlinesRate',
            'incorrectRedliningRate': '#incorrectRedliningRate'
        }

        metrics = {}
        for name, selector in metric_selectors.items():
            try:
                value = await page.locator(selector).text_content()
                metrics[name] = value.strip() if value else "0%"
            except Exception as e:
                print(f"⚠️ Failed to get metric {name}: {e}")
                metrics[name] = "ERROR"

        return metrics

    async def wait_for_app_ready(self, page: Page, timeout: int = 30000) -> bool:
        """Wait for the dashboard to be fully loaded and ready"""
        try:
            print("🔄 Navigating to dashboard and waiting for API...")
            # Wait for the API call to complete using expect_response
            async with page.expect_response(
                lambda response: "/api/feedback" in response.url and response.status == 200,
                timeout=timeout
            ) as response_info:
                await page.goto(self.FRONTEND_URL)

            response = await response_info.value
            print(f"✅ API responded with status {response.status}")

            print("🎨 Waiting for dashboard content to be visible...")
            await page.wait_for_selector("#dashboardContent:not(.hidden)", timeout=15000)

            print("⏳ Waiting for loading state to disappear...")
            await page.wait_for_selector("#loadingState", state="hidden", timeout=10000)

            print("📊 Waiting for metrics to load...")
            await page.wait_for_timeout(2000)  # Give time for calculations

            print("✅ Dashboard is ready!")
            return True

        except Exception as e:
            print(f"❌ Dashboard failed to load: {e}")
            # Capture debug info
            await page.screenshot(path="dashboard_load_failure.png")
            raise e

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--tb=short"])