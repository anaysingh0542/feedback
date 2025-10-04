#!/usr/bin/env python3

"""
Test helper utilities for Playwright tests
"""

import time
from typing import List, Dict, Any, Optional
from playwright.async_api import Page, expect

class TestDataGenerator:
    """Generate mock test data that matches the API response format"""

    @staticmethod
    def create_feedback_record(
        client: str = "TestClient",
        cdr_id: str = "CDR001",
        doc_name: str = "test document",
        user: str = "Test User",
        date_time: str = "01-01-2025",
        issue_type: str = "Test Type",
        issue_name: str = "Test Issue",
        core_conditional: str = "Core",
        issue_or_non_issue: str = "Issue",
        feedback_sentiment: str = "Thumbs Down",
        **kwargs
    ) -> Dict[str, Any]:
        """Create a single feedback record with sensible defaults"""

        base_record = {
            "Client": client,
            "CDR ID": cdr_id,
            "Doc Name": doc_name,
            "User": user,
            "Date/Time": date_time,
            "Type": issue_type,
            "Issue Name": issue_name,
            "Core/Conditional": core_conditional,
            "Issue/Non-Issue": issue_or_non_issue,
            "Feedback Sentiment": feedback_sentiment,
            "Prompt": "Test prompt",
            "Issue Identification Error": "",
            "Issue Location Error": "",
            "Issue Summary Error": "",
            "Redlining Error": "",
            "Comment": "Test comment",
            "Golden Set Summary": "",
            "Golden Set References": ""
        }

        # Override with any provided kwargs
        base_record.update(kwargs)
        return base_record

    @staticmethod
    def create_dataset_with_errors(
        total_records: int = 10,
        error_percentage: float = 0.2
    ) -> List[Dict[str, Any]]:
        """Create a dataset with a specific percentage of error records"""

        records = []
        error_count = int(total_records * error_percentage)

        # Create records with errors
        for i in range(error_count):
            record = TestDataGenerator.create_feedback_record(
                cdr_id=f"CDR{i+1:03d}",
                doc_name=f"error_document_{i+1}",
                user=f"Error User {i+1}",
                # Add random errors
                **{
                    "Issue Identification Error": "Yes" if i % 2 == 0 else "",
                    "Issue Summary Error": "Yes" if i % 3 == 0 else "",
                    "Redlining Error": "Yes" if i % 4 == 0 else "",
                }
            )
            records.append(record)

        # Create clean records
        for i in range(error_count, total_records):
            record = TestDataGenerator.create_feedback_record(
                cdr_id=f"CDR{i+1:03d}",
                doc_name=f"clean_document_{i+1}",
                user=f"Clean User {i+1}",
                feedback_sentiment="Thumbs Up"
            )
            records.append(record)

        return records

    @staticmethod
    def create_multi_client_dataset(
        clients: List[str] = ["DXC", "IBMGN"],
        records_per_client: int = 5
    ) -> List[Dict[str, Any]]:
        """Create a dataset with multiple clients"""

        records = []
        for client in clients:
            for i in range(records_per_client):
                record = TestDataGenerator.create_feedback_record(
                    client=client,
                    cdr_id=f"{client}_CDR{i+1:03d}",
                    doc_name=f"{client.lower()}_document_{i+1}",
                    user=f"{client} User {i+1}"
                )
                records.append(record)

        return records

class DashboardAssertions:
    """Common assertion patterns for dashboard tests"""

    @staticmethod
    async def assert_error_rate_is_percentage(page: Page, rate_element_id: str):
        """Assert that an error rate element contains a valid percentage"""
        element = page.locator(f"#{rate_element_id}")
        await expect(element).to_be_visible()

        text = await element.text_content()
        assert text is not None, f"{rate_element_id} should have content"
        assert "%" in text, f"{rate_element_id} should display as percentage"

        # Extract and validate percentage value
        try:
            percentage = float(text.replace("%", ""))
            assert 0 <= percentage <= 100, f"{rate_element_id} should be between 0% and 100%"
            return percentage
        except ValueError:
            raise AssertionError(f"Could not parse percentage from {rate_element_id}: {text}")

    @staticmethod
    async def assert_chart_is_rendered(page: Page, chart_id: str):
        """Assert that a chart canvas is properly rendered"""
        canvas = page.locator(f"#{chart_id}")
        await expect(canvas).to_be_visible()

        width = await canvas.get_attribute('width')
        height = await canvas.get_attribute('height')

        assert width is not None, f"{chart_id} should have width attribute"
        assert height is not None, f"{chart_id} should have height attribute"

        width_num = int(width) if width and width.isdigit() else 0
        height_num = int(height) if height and height.isdigit() else 0

        assert width_num > 0, f"{chart_id} should have positive width"
        assert height_num > 0, f"{chart_id} should have positive height"

        return {"width": width_num, "height": height_num}

    @staticmethod
    async def assert_total_entries_count(page: Page, expected_count: int):
        """Assert that the total entries display shows the expected count"""
        total_element = page.locator("#totalEntries")
        await expect(total_element).to_be_visible()

        total_text = await total_element.text_content()
        total_num = int(total_text.strip()) if total_text and total_text.strip().isdigit() else 0

        assert total_num == expected_count, f"Expected {expected_count} entries, got {total_num}"
        return total_num

    @staticmethod
    async def assert_filter_reduces_count(
        page: Page,
        filter_selector: str,
        filter_value: str,
        original_count: int
    ):
        """Assert that applying a filter reduces or maintains the entry count"""
        # Apply filter
        await page.select_option(filter_selector, filter_value)
        await page.wait_for_timeout(500)  # Wait for filter to apply

        # Check new count
        filtered_text = await page.locator("#totalEntries").text_content()
        filtered_count = int(filtered_text.strip()) if filtered_text and filtered_text.strip().isdigit() else 0

        assert filtered_count <= original_count, \
            f"Filter '{filter_value}' should not increase count from {original_count} to {filtered_count}"

        return filtered_count

class PerformanceHelpers:
    """Helpers for performance testing"""

    @staticmethod
    async def measure_load_time(page: Page, url: str, timeout: int = 30000) -> float:
        """Measure how long it takes for a page to fully load"""
        start_time = time.time()

        await page.goto(url, timeout=timeout)
        await page.wait_for_load_state("networkidle")

        end_time = time.time()
        return end_time - start_time

    @staticmethod
    async def measure_interaction_time(page: Page, interaction_func) -> float:
        """Measure how long an interaction takes"""
        start_time = time.time()
        await interaction_func()
        end_time = time.time()
        return end_time - start_time

class DebugHelpers:
    """Helpers for debugging failed tests"""

    @staticmethod
    async def capture_debug_info(page: Page, test_name: str):
        """Capture screenshots and page content for debugging"""
        timestamp = int(time.time())

        try:
            # Capture screenshot
            screenshot_path = f"debug_{test_name}_{timestamp}.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            print(f"📸 Debug screenshot saved: {screenshot_path}")

            # Capture page HTML
            content = await page.content()
            html_path = f"debug_{test_name}_{timestamp}.html"
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"💾 Page content saved: {html_path}")

            return {"screenshot": screenshot_path, "html": html_path}

        except Exception as e:
            print(f"⚠️ Failed to capture debug info: {e}")
            return None

    @staticmethod
    async def get_console_errors(page: Page) -> List[str]:
        """Get console error messages from the page"""
        console_errors = []

        def handle_console(msg):
            if msg.type == 'error':
                console_errors.append(msg.text)

        page.on("console", handle_console)
        return console_errors

class APIHelpers:
    """Helpers for API testing and mocking"""

    @staticmethod
    def validate_api_response_structure(data: List[Dict[str, Any]]) -> bool:
        """Validate that API response has the expected structure"""
        if not isinstance(data, list):
            return False

        if len(data) == 0:
            return True  # Empty response is valid

        required_fields = [
            'Client', 'CDR ID', 'Doc Name', 'User', 'Date/Time',
            'Type', 'Issue Name', 'Core/Conditional', 'Issue/Non-Issue',
            'Feedback Sentiment'
        ]

        first_record = data[0]
        for field in required_fields:
            if field not in first_record:
                print(f"❌ Missing required field: {field}")
                return False

        return True

    @staticmethod
    async def wait_for_api_response(page: Page, endpoint: str, timeout: int = 10000):
        """Wait for a specific API endpoint to respond"""
        async with page.expect_response(
            lambda response: endpoint in response.url,
            timeout=timeout
        ) as response_info:
            pass

        response = await response_info.value
        return response