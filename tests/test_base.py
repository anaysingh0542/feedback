# test_base.py
import pytest
from playwright.async_api import async_playwright, expect, Page
import asyncio
import json
from typing import List, Dict, Any, Optional
import time

class BasePlaywrightTest:
    """Base class with common functionality for all Playwright tests"""

    @pytest.fixture
    async def browser_setup(self, request):
        """Setup browser and page with proper teardown"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True,  # Set to False for debugging
                slow_mo=50
            )
            context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                ignore_https_errors=True
            )
            page = await context.new_page()

            # Global error handling and logging
            page.on("pageerror", lambda error: print(f"🚨 Page error: {error}"))
            page.on("requestfailed", lambda request: print(f"⚠️ Request failed: {request.url} - {request.failure}"))
            page.on("response", lambda response: self._log_response(response))

            yield page
            await context.close()
            await browser.close()

    def _log_response(self, response):
        """Log API responses for debugging"""
        if "/api/" in response.url:
            status_emoji = "✅" if response.status < 400 else "❌"
            print(f"{status_emoji} API Response: {response.url} - {response.status}")

    async def wait_for_app_ready(self, page: Page, timeout: int = 30000) -> bool:
        """
        Comprehensive wait strategy for application readiness

        Args:
            page: Playwright page object
            timeout: Maximum time to wait in milliseconds

        Returns:
            bool: True if app is ready, raises exception otherwise
        """
        start_time = time.time()

        try:
            print("🔄 Waiting for app to be ready...")

            # Step 1: Navigate and wait for API response
            print("📡 Waiting for API response...")
            async with page.expect_response(
                lambda r: "/api/feedback" in r.url,
                timeout=timeout
            ) as response_info:
                await page.goto("http://localhost:8000")

            response = await response_info.value

            if response.status != 200:
                await self._capture_debug_info(page, f"api_error_{response.status}")
                raise AssertionError(f"API returned status {response.status}")

            print(f"✅ API responded with status {response.status}")

            # Step 2: Wait for content rendering
            print("🎨 Waiting for content to render...")
            await page.wait_for_selector("#dashboardContent:not(.hidden)", timeout=15000)

            # Step 3: Wait for network to be idle
            print("🌐 Waiting for network idle...")
            await page.wait_for_load_state("networkidle", timeout=10000)

            # Step 4: Verify minimum data is loaded
            print("📊 Verifying data is loaded...")
            await expect(page.locator("#dashboardContent")).to_be_visible()
            await expect(page.locator("#dashboardContent")).not_to_have_class('hidden')

            # Step 5: Wait for any loading indicators to disappear
            loading_indicators = [
                ".loading-spinner",
                ".loader",
                "[data-testid='loading']",
                ".skeleton"
            ]

            for indicator in loading_indicators:
                try:
                    await page.wait_for_selector(indicator, state="hidden", timeout=2000)
                except:
                    pass  # Indicator might not exist, which is fine

            elapsed_time = time.time() - start_time
            print(f"✅ App ready in {elapsed_time:.2f} seconds")
            return True

        except Exception as e:
            elapsed_time = time.time() - start_time
            print(f"❌ App failed to be ready after {elapsed_time:.2f} seconds")
            await self._capture_debug_info(page, f"app_not_ready_{int(elapsed_time)}")
            raise e

    async def wait_for_api_completion(self, page: Page, endpoint: str = "/api/feedback") -> Dict[str, Any]:
        """
        Wait for specific API endpoint to complete and return response data

        Args:
            page: Playwright page object
            endpoint: API endpoint to wait for

        Returns:
            Dict containing response data
        """
        async with page.expect_response(
            lambda response: endpoint in response.url and response.status == 200
        ) as response_info:
            if not page.url.startswith("http://localhost:8000"):
                await page.goto("http://localhost:8000")

        response = await response_info.value
        response_data = await response.json()

        print(f"📊 API {endpoint} returned {len(response_data) if isinstance(response_data, list) else 'N/A'} records")
        return response_data

    async def get_table_data(self, page: Page) -> List[List[str]]:
        """
        Extract table data for validation

        Args:
            page: Playwright page object

        Returns:
            List of rows, each row is a list of cell contents
        """
        await page.wait_for_selector("tbody tr")

        rows = page.locator("tbody tr")
        row_count = await rows.count()

        data = []
        for i in range(row_count):
            row = rows.nth(i)
            cells = await row.locator("td").all_text_contents()
            data.append(cells)

        print(f"📋 Extracted {len(data)} rows of table data")
        return data

    async def get_table_headers(self, page: Page) -> List[str]:
        """Extract table headers"""
        await page.wait_for_selector("thead th")
        headers = await page.locator("thead th").all_text_contents()
        print(f"📝 Found headers: {headers}")
        return headers

    async def verify_table_structure(self, page: Page, expected_headers: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Verify basic table structure and return metrics

        Args:
            page: Playwright page object
            expected_headers: Optional list of expected header names

        Returns:
            Dict containing table metrics
        """
        # Wait for table to exist
        await page.wait_for_selector("table")

        # Get headers
        headers = await self.get_table_headers(page)

        # Validate headers if provided
        if expected_headers:
            for expected_header in expected_headers:
                assert any(expected_header.lower() in header.lower() for header in headers), \
                    f"Expected header '{expected_header}' not found in {headers}"

        # Get row count
        rows = page.locator("tbody tr")
        row_count = await rows.count()

        # Verify structure
        if row_count > 0:
            first_row = rows.first
            cell_count = await first_row.locator("td").count()

            assert cell_count == len(headers), \
                f"Row has {cell_count} cells but {len(headers)} headers"

        metrics = {
            "headers": headers,
            "header_count": len(headers),
            "row_count": row_count,
            "has_data": row_count > 0
        }

        print(f"📊 Table structure: {metrics}")
        return metrics

    async def verify_data_patterns(self, page: Page, sample_size: int = 5) -> bool:
        """
        Verify data patterns in the first few rows

        Args:
            page: Playwright page object
            sample_size: Number of rows to check

        Returns:
            bool: True if patterns are valid
        """
        data = await self.get_table_data(page)
        rows_to_check = min(sample_size, len(data))

        for i in range(rows_to_check):
            row = data[i]

            # Basic validations
            assert len(row) > 0, f"Row {i} is empty"

            # Check for suspicious patterns
            empty_cells = sum(1 for cell in row if not cell.strip())
            if empty_cells == len(row):
                print(f"⚠️ Row {i} has all empty cells")

            # Validate CDR ID pattern if present (assuming it's in column 1)
            if len(row) > 1 and row[1].strip():
                cdr_id = row[1].strip()
                if cdr_id != "-" and "CDR" not in cdr_id:
                    print(f"⚠️ Row {i} has unusual CDR ID pattern: {cdr_id}")

        print(f"✅ Data patterns verified for {rows_to_check} rows")
        return True

    async def _capture_debug_info(self, page: Page, suffix: str = ""):
        """Capture debug information when tests fail"""
        timestamp = int(time.time())
        filename_base = f"debug_{timestamp}_{suffix}" if suffix else f"debug_{timestamp}"

        try:
            # Capture screenshot
            await page.screenshot(path=f"{filename_base}.png", full_page=True)
            print(f"📸 Debug screenshot saved: {filename_base}.png")

            # Capture page content
            content = await page.content()
            with open(f"{filename_base}.html", "w", encoding="utf-8") as f:
                f.write(content)
            print(f"💾 Page content saved: {filename_base}.html")

            # Capture console logs if available
            # Note: This would need to be set up during page creation to capture logs

        except Exception as e:
            print(f"⚠️ Failed to capture debug info: {e}")

    async def mock_api_response(self, page: Page, endpoint: str, mock_data: Any):
        """
        Mock an API endpoint with specific data

        Args:
            page: Playwright page object
            endpoint: API endpoint to mock
            mock_data: Data to return from the mock
        """
        await page.route(f"**{endpoint}", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(mock_data)
        ))
        print(f"🎭 Mocked endpoint {endpoint} with {len(mock_data) if isinstance(mock_data, list) else 'custom'} data")

    async def wait_for_element_with_text(self, page: Page, selector: str, text: str, timeout: int = 10000):
        """Wait for an element with specific text content"""
        await page.wait_for_function(
            f"document.querySelector('{selector}')?.textContent?.includes('{text}')",
            timeout=timeout
        )

    async def assert_no_console_errors(self, page: Page):
        """Assert that no console errors occurred (requires setup during page creation)"""
        # This would need to be implemented with console log collection
        # For now, it's a placeholder for future implementation
        pass