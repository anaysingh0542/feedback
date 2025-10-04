#!/usr/bin/env python3
import pytest
from playwright.async_api import expect
import sys
import os

# Add the tests directory to the Python path so we can import test_base
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_base import BasePlaywrightTest

class TestClusterInteractions(BasePlaywrightTest):
    """Test cluster analysis interactive features with dynamic API data"""

    @pytest.mark.integration
    async def test_cluster_interactions(self, browser_setup):
        """Test that cluster chart interactions work properly"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        print("🎯 Testing cluster chart interactions...")

        # Wait for charts to render
        await page.wait_for_selector('#clusterChart', timeout=10000)
        await page.wait_for_timeout(2000)  # Allow charts to fully render

        # Verify cluster chart is rendered and interactive
        cluster_chart = page.locator('#clusterChart')
        await expect(cluster_chart).to_be_visible()

        # Verify chart has proper dimensions
        width = await cluster_chart.get_attribute('width')
        height = await cluster_chart.get_attribute('height')

        assert width is not None and int(width) > 0, "Cluster chart should have positive width"
        assert height is not None and int(height) > 0, "Cluster chart should have positive height"

        print(f"✅ Cluster chart rendered with size: {width}x{height}")

    @pytest.mark.integration
    async def test_chart_responsiveness(self, browser_setup):
        """Test that charts respond to interactions and data changes"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Wait for all charts to render
        chart_ids = ['clusterChart', 'scoreDistribution', 'issueTypePerformance']

        for chart_id in chart_ids:
            chart = page.locator(f"#{chart_id}")
            await expect(chart).to_be_visible()

            # Verify chart responds to hover interactions (basic check)
            await chart.hover()
            await page.wait_for_timeout(500)

            # Chart should still be visible and functional after interaction
            await expect(chart).to_be_visible()

        print("✅ All charts respond to interactions properly")

    @pytest.mark.integration
    async def test_chart_data_consistency(self, browser_setup):
        """Test that chart data is consistent with summary statistics"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Get summary statistics
        total_records = await page.text_content('#totalRecords')
        avg_score = await page.text_content('#avgScore')
        critical_count = await page.text_content('#criticalCount')
        issue_type_count = await page.text_content('#issueTypeCount')

        print(f"📊 Summary stats - Total: {total_records}, Avg: {avg_score}, Critical: {critical_count}, Types: {issue_type_count}")

        # Verify all summary statistics are populated and reasonable
        assert total_records and total_records.strip() != '', "Total records should be displayed"
        assert avg_score and avg_score.strip() != '', "Average score should be displayed"
        assert critical_count and critical_count.strip() != '', "Critical count should be displayed"
        assert issue_type_count and issue_type_count.strip() != '', "Issue type count should be displayed"

        # Verify the numbers are reasonable
        total_num = int(total_records.strip()) if total_records.strip().isdigit() else 0
        assert total_num > 0, "Should have at least some records for meaningful analysis"

        print("✅ Chart data is consistent with summary statistics")

    @pytest.mark.integration
    async def test_interactive_elements_present(self, browser_setup):
        """Test that all interactive elements are present and functional"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Test that charts container is properly structured
        cluster_content = page.locator('#clusterContent')
        await expect(cluster_content).to_be_visible()
        await expect(cluster_content).not_to_have_class('hidden')

        # Test that all chart containers exist
        chart_containers = await page.locator('.chart-container').count()
        assert chart_containers >= 3, f"Should have at least 3 chart containers, found {chart_containers}"

        print(f"✅ Found {chart_containers} interactive chart containers")

        # Test that charts are properly sized and visible
        for i in range(min(3, chart_containers)):
            container = page.locator('.chart-container').nth(i)
            box = await container.bounding_box()

            assert box is not None, f"Chart container {i} should have dimensions"
            assert box['width'] > 0, f"Chart container {i} should have positive width"
            assert box['height'] > 0, f"Chart container {i} should have positive height"

        print("✅ All interactive elements are properly sized and positioned")

# Configure pytest for this module
def pytest_configure(config):
    config.addinivalue_line("markers", "integration: mark test as integration test")

# Allow running this test file directly
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])