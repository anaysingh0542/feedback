#!/usr/bin/env python3

import pytest
from playwright.async_api import expect
import json
import sys
import os

# Add the tests directory to the Python path so we can import test_base
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_base import BasePlaywrightTest

class TestDashboardMocked(BasePlaywrightTest):
    """
    Unit tests for dashboard using mocked API responses
    These tests run faster and are more predictable than integration tests
    """

    @pytest.fixture
    def sample_mock_data(self):
        """Provide sample mock data that matches the API response format"""
        return [
            {
                "Client": "DXC",
                "CDR ID": "CDR03498",
                "Doc Name": "master service agreement",
                "User": "Thomas Brogan",
                "Date/Time": "05-09-2025",
                "Type": "Limitation of Liability",
                "Issue Name": "Proportional reduction of liability",
                "Core/Conditional": "Core",
                "Issue/Non-Issue": "Issue",
                "Feedback Sentiment": "Thumbs Down",
                "Prompt": "Test prompt...",
                "Issue Identification Error": "",
                "Issue Location Error": "",
                "Issue Summary Error": "",
                "Redlining Error": "",
                "Comment": "Test comment",
                "Golden Set Summary": "",
                "Golden Set References": ""
            },
            {
                "Client": "IBMGN",
                "CDR ID": "CDR03499",
                "Doc Name": "service level agreement",
                "User": "Jane Smith",
                "Date/Time": "06-09-2025",
                "Type": "Service Levels",
                "Issue Name": "Response time requirements",
                "Core/Conditional": "Conditional",
                "Issue/Non-Issue": "Non-Issue",
                "Feedback Sentiment": "Thumbs Up",
                "Prompt": "Another test prompt...",
                "Issue Identification Error": "Yes",
                "Issue Location Error": "",
                "Issue Summary Error": "",
                "Redlining Error": "",
                "Comment": "Another test comment",
                "Golden Set Summary": "",
                "Golden Set References": ""
            },
            {
                "Client": "DXC",
                "CDR ID": "CDR03500",
                "Doc Name": "purchase agreement",
                "User": "Bob Johnson",
                "Date/Time": "07-09-2025",
                "Type": "Payment Terms",
                "Issue Name": "Late payment penalties",
                "Core/Conditional": "Core",
                "Issue/Non-Issue": "Issue",
                "Feedback Sentiment": "Thumbs Down",
                "Prompt": "Third test prompt...",
                "Issue Identification Error": "",
                "Issue Location Error": "Yes",
                "Issue Summary Error": "",
                "Redlining Error": "",
                "Comment": "Third test comment",
                "Golden Set Summary": "",
                "Golden Set References": ""
            }
        ]

    @pytest.mark.unit
    async def test_dashboard_with_known_data(self, browser_setup, sample_mock_data):
        """Test dashboard functionality with known, controlled data"""
        page = browser_setup

        # Mock the API endpoint with our test data
        await self.mock_api_response(page, "/api/feedback", sample_mock_data)

        # Navigate to the dashboard
        await page.goto("http://localhost:8000")

        # Wait for the dashboard to load (but faster since API is mocked)
        await page.wait_for_selector("#dashboardContent")
        await page.wait_for_selector("#totalEntries")

        # Verify exact count matches our mock data
        total_entries = await page.locator("#totalEntries").text_content()
        assert total_entries.strip() == "3", f"Expected 3 entries, got {total_entries}"

        print(f"✅ Dashboard correctly displays {total_entries} mocked entries")

    @pytest.mark.unit
    async def test_client_filter_with_mocked_data(self, browser_setup, sample_mock_data):
        """Test client filtering with predictable mock data"""
        page = browser_setup

        # Mock the API
        await self.mock_api_response(page, "/api/feedback", sample_mock_data)

        await page.goto("http://localhost:8000")
        await page.wait_for_selector("#clientFilter")

        # Test DXC filter (should show 2 entries)
        await page.select_option("#clientFilter", "DXC")
        await page.wait_for_timeout(500)

        dxc_count = await page.locator("#totalEntries").text_content()
        assert dxc_count.strip() == "2", f"DXC filter should show 2 entries, got {dxc_count}"

        # Test IBMGN filter (should show 1 entry)
        await page.select_option("#clientFilter", "IBMGN")
        await page.wait_for_timeout(500)

        ibmgn_count = await page.locator("#totalEntries").text_content()
        assert ibmgn_count.strip() == "1", f"IBMGN filter should show 1 entry, got {ibmgn_count}"

        # Test All filter (should show 3 entries)
        await page.select_option("#clientFilter", "all")
        await page.wait_for_timeout(500)

        all_count = await page.locator("#totalEntries").text_content()
        assert all_count.strip() == "3", f"All filter should show 3 entries, got {all_count}"

        print("✅ Client filtering works correctly with mocked data")

    @pytest.mark.unit
    async def test_error_rate_calculations_with_known_errors(self, browser_setup):
        """Test error rate calculations with data containing known error patterns"""

        # Create mock data with specific error patterns for testing
        mock_data_with_errors = [
            {
                "Client": "TestClient",
                "CDR ID": "CDR001",
                "Doc Name": "test doc",
                "User": "Test User",
                "Date/Time": "01-01-2025",
                "Type": "Test Type",
                "Issue Name": "Test Issue",
                "Core/Conditional": "Core",
                "Issue/Non-Issue": "Issue",
                "Feedback Sentiment": "Thumbs Down",
                "Prompt": "Test",
                "Issue Identification Error": "Yes",  # This should contribute to false positive rate
                "Issue Location Error": "",
                "Issue Summary Error": "Yes",        # This should contribute to incorrect summary rate
                "Redlining Error": "",
                "Comment": "Test",
                "Golden Set Summary": "",
                "Golden Set References": ""
            },
            {
                "Client": "TestClient",
                "CDR ID": "CDR002",
                "Doc Name": "test doc 2",
                "User": "Test User 2",
                "Date/Time": "02-01-2025",
                "Type": "Test Type 2",
                "Issue Name": "Test Issue 2",
                "Core/Conditional": "Core",
                "Issue/Non-Issue": "Issue",
                "Feedback Sentiment": "Thumbs Up",
                "Prompt": "Test 2",
                "Issue Identification Error": "",
                "Issue Location Error": "",
                "Issue Summary Error": "",
                "Redlining Error": "",
                "Comment": "Test 2",
                "Golden Set Summary": "",
                "Golden Set References": ""
            }
        ]

        page = browser_setup
        await self.mock_api_response(page, "/api/feedback", mock_data_with_errors)

        await page.goto("http://localhost:8000")
        await page.wait_for_selector("#dashboardContent")

        # Wait for calculations to complete
        await page.wait_for_timeout(1000)

        # Check that error rates are calculated (should be 50% for the errors we set)
        false_positive_rate = await page.locator("#falsePositiveRate").text_content()
        incorrect_summary_rate = await page.locator("#incorrectSummaryRate").text_content()

        # The rates should be calculated based on our controlled data
        print(f"📊 False Positive Rate: {false_positive_rate}")
        print(f"📊 Incorrect Summary Rate: {incorrect_summary_rate}")

        # Both should be 50% (1 out of 2 records has the error)
        assert "50%" in false_positive_rate, f"Expected 50% false positive rate, got {false_positive_rate}"
        assert "50%" in incorrect_summary_rate, f"Expected 50% incorrect summary rate, got {incorrect_summary_rate}"

        print("✅ Error rate calculations working correctly with controlled data")

    @pytest.mark.unit
    async def test_empty_data_handling(self, browser_setup):
        """Test how dashboard handles empty API response"""
        page = browser_setup

        # Mock empty API response
        await self.mock_api_response(page, "/api/feedback", [])

        await page.goto("http://localhost:8000")
        await page.wait_for_selector("#dashboardContent")

        # Should show 0 entries
        total_entries = await page.locator("#totalEntries").text_content()
        assert total_entries.strip() == "0", f"Expected 0 entries for empty data, got {total_entries}"

        # Error rates should be 0% or show "N/A"
        false_positive_rate = await page.locator("#falsePositiveRate").text_content()
        assert false_positive_rate in ["0%", "N/A", ""], f"Unexpected false positive rate for empty data: {false_positive_rate}"

        print("✅ Dashboard handles empty data gracefully")

# Configure pytest markers for this file
def pytest_configure(config):
    config.addinivalue_line("markers", "unit: mark test as unit test")

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])