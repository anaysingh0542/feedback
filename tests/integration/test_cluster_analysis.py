#!/usr/bin/env python3
import pytest
from playwright.async_api import expect
import sys
import os

# Add the tests directory to the Python path so we can import test_base
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_base import BasePlaywrightTest

class TestClusterAnalysis(BasePlaywrightTest):
    """Test cluster analysis functionality with dynamic API data"""

    @pytest.mark.integration
    async def test_cluster_analysis(self, browser_setup):
        """Test that cluster analysis page loads and displays data correctly"""
        page = browser_setup

        print("Loading cluster analysis page...")
        await page.goto("http://localhost:8000/cluster_analysis_api.html")

        # Wait for content to show using our robust wait strategy
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)
        print("Content loaded")

        # Summary stats present and numeric
        total_records = await page.text_content('#totalRecords')
        avg_score = await page.text_content('#avgScore')
        critical_count = await page.text_content('#criticalCount')
        issue_type_count = await page.text_content('#issueTypeCount')
        print(f"Total: {total_records}, Avg: {avg_score}, Critical: {critical_count}, Types: {issue_type_count}")

        # Flexible assertions for dynamic data
        assert total_records is not None and total_records.strip() != '', "Total records should be displayed"
        assert avg_score is not None and avg_score.strip() != '', "Average score should be displayed"
        assert critical_count is not None and critical_count.strip() != '', "Critical count should be displayed"
        assert issue_type_count is not None and issue_type_count.strip() != '', "Issue type count should be displayed"

        # Validate that the values are reasonable
        total_num = int(total_records.strip()) if total_records.strip().isdigit() else 0
        assert total_num > 0, "Should have at least some records"

        critical_num = int(critical_count.strip()) if critical_count.strip().isdigit() else 0
        assert critical_num >= 0, "Critical count should be non-negative"

        issue_type_num = int(issue_type_count.strip()) if issue_type_count.strip().isdigit() else 0
        assert issue_type_num > 0, "Should have at least one issue type"

    @pytest.mark.integration
    async def test_cluster_charts_render(self, browser_setup):
        """Test that all cluster analysis charts render properly"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Test that all required charts are present and have proper dimensions
        chart_ids = ['clusterChart', 'scoreDistribution', 'issueTypePerformance']

        for chart_id in chart_ids:
            print(f"Testing chart: {chart_id}")

            # Verify chart canvas exists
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

            print(f"✅ {chart_id} rendered with size: {width}x{height}")

# Configure pytest for this module
def pytest_configure(config):
    config.addinivalue_line("markers", "integration: mark test as integration test")

# Allow running this test file directly
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

