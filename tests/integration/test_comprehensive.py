#!/usr/bin/env python3
import pytest
from playwright.async_api import expect
import sys
import os

# Add the tests directory to the Python path so we can import test_base
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_base import BasePlaywrightTest

class TestDashboardComprehensive(BasePlaywrightTest):
    """Comprehensive end-to-end tests for the entire dashboard functionality"""

    @pytest.mark.integration
    async def test_dashboard_comprehensive(self, browser_setup):
        """Comprehensive test covering all major dashboard functionality"""
        page = browser_setup

        print("🚀 Starting comprehensive dashboard test...")

        # Use our robust wait strategy
        await self.wait_for_app_ready(page)

        # Test 1: Check core dashboard structure
        print("\n📊 Testing Core Dashboard Structure")
        await expect(page.locator("#dashboardContent")).to_be_visible()
        await expect(page.locator("#dashboardContent")).not_to_have_class('hidden')

        # Test 2: Check total entries display
        total_entries_element = page.locator('#totalEntries')
        await expect(total_entries_element).to_be_visible()
        total_entries = await total_entries_element.text_content()
        print(f"Total Entries: {total_entries}")

        # Validate total entries is reasonable
        total_num = int(total_entries.strip()) if total_entries and total_entries.strip().isdigit() else 0
        assert total_num > 0, "Should have at least some feedback entries"
        assert total_num < 50000, "Should not have unreasonably large number of entries"

    @pytest.mark.integration
    async def test_error_analysis_comprehensive(self, browser_setup):
        """Test all error analysis ratios comprehensively"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n🔍 Testing Error Analysis Ratios Comprehensively")

        error_rate_elements = [
            'falsePositiveRate', 'falseNegativeRate', 'incorrectSummaryRate',
            'poorSummaryRate', 'wrongReferenceRate', 'poorReferenceRate',
            'unnecessaryRedlinesRate', 'incorrectRedliningRate'
        ]

        valid_rates = 0
        for rate_id in error_rate_elements:
            element = page.locator(f"#{rate_id}")
            await expect(element).to_be_visible()

            value = await element.text_content()
            print(f"  📈 {rate_id}: {value}")

            # Validate it's a proper percentage
            assert value is not None, f"{rate_id} should have content"
            assert "%" in value, f"{rate_id} should display as percentage"

            try:
                percentage = float(value.replace("%", ""))
                assert 0 <= percentage <= 100, f"{rate_id} should be between 0% and 100%"

                if percentage > 0:
                    valid_rates += 1
                    print(f"    ✅ {rate_id} has meaningful value: {percentage}%")
                else:
                    print(f"    ℹ️ {rate_id} is 0% (may be valid)")

            except ValueError:
                print(f"    ⚠️ Could not parse percentage from {rate_id}: {value}")

        print(f"\n📊 Summary: {valid_rates}/{len(error_rate_elements)} rates have non-zero values")

    @pytest.mark.integration
    async def test_all_charts_comprehensive(self, browser_setup):
        """Test all dashboard charts comprehensively"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n📊 Testing All Charts Comprehensively")

        chart_elements = [
            'issueTypeChart',
            'timeChart',
            'contributorsChart',
            'issueNameChart'
        ]

        for chart_id in chart_elements:
            print(f"  🎯 Testing {chart_id}")

            # Verify chart canvas exists and is visible
            canvas = page.locator(f"#{chart_id}")
            await expect(canvas).to_be_visible()

            # Verify canvas has proper dimensions
            width = await canvas.get_attribute('width')
            height = await canvas.get_attribute('height')

            assert width is not None, f"{chart_id} should have width"
            assert height is not None, f"{chart_id} should have height"

            width_num = int(width) if width and width.isdigit() else 0
            height_num = int(height) if height and height.isdigit() else 0

            assert width_num > 0, f"{chart_id} should have positive width"
            assert height_num > 0, f"{chart_id} should have positive height"

            # Test basic interactivity
            await canvas.hover()
            await page.wait_for_timeout(300)

            # Verify chart is still functional after interaction
            await expect(canvas).to_be_visible()

            print(f"    ✅ {chart_id} rendered and interactive: {width}x{height}")

    @pytest.mark.integration
    async def test_client_filter_comprehensive(self, browser_setup):
        """Test client filtering functionality comprehensively"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n🔽 Testing Client Filter Comprehensively")

        # Get initial state
        filter_dropdown = page.locator("#clientFilter")
        await expect(filter_dropdown).to_be_visible()

        initial_total_text = await page.locator("#totalEntries").text_content()
        initial_total = int(initial_total_text.strip()) if initial_total_text and initial_total_text.strip().isdigit() else 0

        print(f"  📊 Initial total entries: {initial_total}")

        # Get all available filter options
        options = await filter_dropdown.locator("option").all_text_contents()
        print(f"  🎯 Available filter options: {options}")

        # Test each client filter
        client_options = [opt for opt in options if opt.lower() not in ['all', 'all clients']]
        filter_results = {}

        for client in client_options:
            print(f"  🔍 Testing filter: {client}")

            # Select the client filter
            await filter_dropdown.select_option(client)
            await page.wait_for_timeout(1000)  # Wait for filter to apply

            # Get filtered count
            filtered_total_text = await page.locator("#totalEntries").text_content()
            filtered_total = int(filtered_total_text.strip()) if filtered_total_text and filtered_total_text.strip().isdigit() else 0

            print(f"    📈 {client} entries: {filtered_total}")

            # Validate filter results
            assert filtered_total >= 0, f"Filtered count for {client} should be non-negative"
            assert filtered_total <= initial_total, f"Filtered count for {client} should not exceed total"

            filter_results[client] = filtered_total

        # Test "All" filter returns to original count
        await filter_dropdown.select_option('all')
        await page.wait_for_timeout(1000)

        final_total_text = await page.locator("#totalEntries").text_content()
        final_total = int(final_total_text.strip()) if final_total_text and final_total_text.strip().isdigit() else 0

        assert final_total == initial_total, "All filter should return to original count"
        print(f"  ✅ All filter restored original count: {final_total}")

        # Verify filter results make sense
        total_filtered = sum(filter_results.values())
        if len(filter_results) > 0:
            print(f"  📊 Filter breakdown: {filter_results}")
            print(f"  📊 Sum of filtered counts: {total_filtered}")

    @pytest.mark.integration
    async def test_data_consistency_comprehensive(self, browser_setup):
        """Test data consistency across all dashboard elements"""
        page = browser_setup

        # Get API data for validation
        api_data = await self.wait_for_api_completion(page, "/api/feedback")
        print(f"\n🔍 Testing Data Consistency (API returned {len(api_data)} records)")

        # Verify dashboard total matches API
        dashboard_total_text = await page.locator("#totalEntries").text_content()
        dashboard_total = int(dashboard_total_text.strip()) if dashboard_total_text and dashboard_total_text.strip().isdigit() else 0

        assert dashboard_total == len(api_data), \
            f"Dashboard shows {dashboard_total} entries but API returned {len(api_data)}"

        print(f"  ✅ Dashboard count matches API data count: {dashboard_total}")

        # Verify data structure consistency
        if len(api_data) > 0:
            first_record = api_data[0]
            expected_fields = [
                'Client', 'CDR ID', 'Doc Name', 'User', 'Date/Time',
                'Type', 'Issue Name', 'Core/Conditional', 'Issue/Non-Issue',
                'Feedback Sentiment'
            ]

            for field in expected_fields:
                assert field in first_record, f"API response should contain '{field}' field"

            print(f"  ✅ API data structure validated ({len(expected_fields)} required fields)")

    @pytest.mark.integration
    async def test_performance_comprehensive(self, browser_setup):
        """Test dashboard performance characteristics"""
        page = browser_setup

        import time
        start_time = time.time()

        # Measure full load time
        await self.wait_for_app_ready(page)
        load_time = time.time() - start_time

        print(f"\n⏱️ Performance Test Results:")
        print(f"  📊 Full dashboard load time: {load_time:.2f} seconds")

        # Performance assertions
        assert load_time < 30, f"Dashboard should load within 30 seconds, took {load_time:.2f}s"

        # Test filter responsiveness
        filter_start = time.time()
        await page.select_option('#clientFilter', 'DXC')
        await page.wait_for_timeout(500)
        filter_time = time.time() - filter_start

        print(f"  🔽 Filter response time: {filter_time:.2f} seconds")
        assert filter_time < 5, f"Filter should respond within 5 seconds, took {filter_time:.2f}s"

        # Reset filter
        await page.select_option('#clientFilter', 'all')

        print(f"  ✅ Performance is within acceptable limits")

    @pytest.mark.integration
    async def test_error_handling_comprehensive(self, browser_setup):
        """Test comprehensive error handling and edge cases"""
        page = browser_setup

        # Collect console messages for error detection
        console_messages = []
        error_messages = []

        def handle_console_message(msg):
            console_messages.append(f"{msg.type}: {msg.text}")
            if msg.type == 'error':
                error_messages.append(msg.text)

        page.on("console", handle_console_message)

        # Load dashboard and perform various operations
        await self.wait_for_app_ready(page)

        # Test various interactions that might cause errors
        await page.select_option('#clientFilter', 'DXC')
        await page.wait_for_timeout(1000)
        await page.select_option('#clientFilter', 'all')
        await page.wait_for_timeout(1000)

        # Test chart interactions
        charts = ['#issueTypeChart', '#timeChart', '#contributorsChart', '#issueNameChart']
        for chart_id in charts:
            chart = page.locator(chart_id)
            if await chart.is_visible():
                await chart.hover()
                await page.wait_for_timeout(300)

        print(f"\n🐛 Error Handling Test Results:")
        print(f"  📝 Total console messages: {len(console_messages)}")
        print(f"  ❌ Error messages: {len(error_messages)}")

        # Display recent console messages for debugging
        if console_messages:
            print("  💬 Recent console messages:")
            for msg in console_messages[-5:]:
                print(f"     {msg}")

        # Assert no critical errors occurred
        critical_errors = [msg for msg in error_messages if 'error' in msg.lower()]
        assert len(critical_errors) == 0, f"Should have no critical errors, found: {critical_errors}"

        print("  ✅ No critical errors detected during comprehensive testing")

# Configure pytest for this module
def pytest_configure(config):
    config.addinivalue_line("markers", "integration: mark test as integration test")

# Allow running this test file directly
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])