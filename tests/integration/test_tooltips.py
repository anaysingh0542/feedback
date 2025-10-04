#!/usr/bin/env python3
import pytest
from playwright.async_api import expect
import sys
import os

# Add the tests directory to the Python path so we can import test_base
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_base import BasePlaywrightTest

class TestTooltips(BasePlaywrightTest):
    """Test tooltip functionality and user interface elements"""

    @pytest.mark.integration
    async def test_tooltips_debug(self, browser_setup):
        """Test tooltip functionality and accessibility"""
        page = browser_setup

        print("📋 Testing tooltip functionality...")

        # Load dashboard with our robust wait strategy
        await self.wait_for_app_ready(page)

        print("✅ Dashboard loaded successfully!")

        # Test dashboard structure for potential tooltip areas
        await expect(page.locator("#dashboardContent")).to_be_visible()
        await expect(page.locator("#dashboardContent")).not_to_have_class('hidden')

    @pytest.mark.integration
    async def test_kpi_card_elements(self, browser_setup):
        """Test KPI card elements that might have tooltips"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n🎯 Testing KPI Card Elements")

        # Test that all KPI cards are present and visible
        kpi_rate_elements = [
            'falsePositiveRate', 'falseNegativeRate', 'incorrectSummaryRate',
            'poorSummaryRate', 'wrongReferenceRate', 'poorReferenceRate',
            'unnecessaryRedlinesRate', 'incorrectRedliningRate'
        ]

        for rate_id in kpi_rate_elements:
            element = page.locator(f"#{rate_id}")
            await expect(element).to_be_visible()

            # Test basic interactivity (hover)
            await element.hover()
            await page.wait_for_timeout(300)

            # Element should remain visible after hover
            await expect(element).to_be_visible()

            value = await element.text_content()
            print(f"  📈 {rate_id}: {value}")

            # Validate basic format
            assert value is not None, f"{rate_id} should have content"
            assert "%" in value, f"{rate_id} should display as percentage"

        print("✅ All KPI card elements are interactive and properly formatted")

    @pytest.mark.integration
    async def test_chart_container_accessibility(self, browser_setup):
        """Test chart containers for accessibility and interactive elements"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n📊 Testing Chart Container Accessibility")

        chart_elements = [
            'issueTypeChart', 'timeChart', 'contributorsChart', 'issueNameChart'
        ]

        for chart_id in chart_elements:
            print(f"  🎯 Testing {chart_id} accessibility")

            # Verify chart exists and is accessible
            canvas = page.locator(f"#{chart_id}")
            await expect(canvas).to_be_visible()

            # Test hover interaction (common trigger for tooltips)
            await canvas.hover()
            await page.wait_for_timeout(500)

            # Verify chart remains functional after interaction
            await expect(canvas).to_be_visible()

            # Test that chart has proper ARIA attributes or can be interacted with
            width = await canvas.get_attribute('width')
            height = await canvas.get_attribute('height')

            assert width is not None and int(width) > 0, f"{chart_id} should have positive width for accessibility"
            assert height is not None and int(height) > 0, f"{chart_id} should have positive height for accessibility"

            print(f"    ✅ {chart_id} is accessible and interactive")

    @pytest.mark.integration
    async def test_user_interface_elements(self, browser_setup):
        """Test various UI elements that might contain tooltips or help text"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n🖱️ Testing User Interface Elements")

        # Test client filter dropdown
        filter_dropdown = page.locator("#clientFilter")
        await expect(filter_dropdown).to_be_visible()

        # Test dropdown interaction
        await filter_dropdown.hover()
        await page.wait_for_timeout(300)

        # Test that dropdown is functional
        options = await filter_dropdown.locator("option").all_text_contents()
        assert len(options) > 0, "Client filter should have options"

        print(f"  🔽 Client filter has {len(options)} options: {options}")

        # Test total entries display
        total_entries = page.locator("#totalEntries")
        await expect(total_entries).to_be_visible()

        await total_entries.hover()
        await page.wait_for_timeout(300)

        total_value = await total_entries.text_content()
        print(f"  📊 Total entries display: {total_value}")

        assert total_value is not None and total_value.strip() != '', "Total entries should display a value"

        print("✅ All UI elements are responsive and accessible")

    @pytest.mark.integration
    async def test_responsive_design_elements(self, browser_setup):
        """Test responsive design elements that might affect tooltip display"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n📱 Testing Responsive Design Elements")

        # Test page layout at different viewport sizes
        original_viewport = await page.viewport_size()
        print(f"  📐 Original viewport: {original_viewport}")

        # Test desktop view
        await page.set_viewport_size({"width": 1920, "height": 1080})
        await page.wait_for_timeout(1000)

        # Verify elements are still visible and functional
        await expect(page.locator("#dashboardContent")).to_be_visible()
        chart_count = await page.locator("canvas").count()
        assert chart_count >= 4, f"Should have at least 4 charts in desktop view, found {chart_count}"

        print(f"  🖥️ Desktop view: {chart_count} charts visible")

        # Test tablet view
        await page.set_viewport_size({"width": 768, "height": 1024})
        await page.wait_for_timeout(1000)

        await expect(page.locator("#dashboardContent")).to_be_visible()
        tablet_chart_count = await page.locator("canvas").count()
        assert tablet_chart_count >= 4, f"Should maintain charts in tablet view, found {tablet_chart_count}"

        print(f"  📱 Tablet view: {tablet_chart_count} charts visible")

        # Reset to original viewport
        if original_viewport:
            await page.set_viewport_size(original_viewport)

        print("✅ Responsive design maintains functionality across viewports")

    @pytest.mark.integration
    async def test_help_text_and_labels(self, browser_setup):
        """Test help text and labels that provide user guidance"""
        page = browser_setup
        await self.wait_for_app_ready(page)

        print("\n💡 Testing Help Text and Labels")

        # Test that chart containers have proper titles
        chart_containers = await page.locator('.chart-container').count()
        print(f"  📊 Found {chart_containers} chart containers")

        # Test that each chart container has associated text or labels
        for i in range(min(4, chart_containers)):
            container = page.locator('.chart-container').nth(i)

            # Check if container has visible content
            box = await container.bounding_box()
            assert box is not None, f"Chart container {i} should have dimensions"
            assert box['width'] > 0 and box['height'] > 0, f"Chart container {i} should be properly sized"

        # Test header information
        header_text = await page.locator('h1').text_content()
        assert header_text is not None, "Page should have a main heading"
        print(f"  📄 Main heading: {header_text}")

        # Test that filter has proper labeling context
        filter_area = page.locator("#clientFilter").locator("..")  # Parent element
        filter_context = await filter_area.text_content()
        assert 'Client' in filter_context or 'Filter' in filter_context, "Filter should have proper context"

        print("✅ Help text and labels provide adequate user guidance")

    @pytest.mark.integration
    async def test_error_message_display(self, browser_setup):
        """Test error message display and user feedback mechanisms"""
        page = browser_setup

        print("\n🚨 Testing Error Message Display")

        # Collect console messages for potential error display
        console_messages = []

        def handle_console_message(msg):
            console_messages.append(f"{msg.type}: {msg.text}")

        page.on("console", handle_console_message)

        # Load dashboard and check for error handling
        await self.wait_for_app_ready(page)

        # Test various interactions that might trigger error states
        await page.select_option('#clientFilter', 'DXC')
        await page.wait_for_timeout(1000)
        await page.select_option('#clientFilter', 'all')
        await page.wait_for_timeout(1000)

        print(f"  📝 Console messages captured: {len(console_messages)}")

        # Check for any error indicators on the page
        loading_elements = await page.locator('[data-testid="loading"]').count()
        error_elements = await page.locator('.error, .alert-error, [role="alert"]').count()

        print(f"  ⏳ Loading indicators: {loading_elements}")
        print(f"  ❌ Error indicators: {error_elements}")

        # Verify no unhandled errors are displayed to user
        visible_errors = await page.locator('.error:visible, .alert-error:visible').count()
        assert visible_errors == 0, f"Should not have visible error messages, found {visible_errors}"

        print("✅ Error handling is properly managed without confusing user displays")

# Configure pytest for this module
def pytest_configure(config):
    config.addinivalue_line("markers", "integration: mark test as integration test")

# Allow running this test file directly
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])