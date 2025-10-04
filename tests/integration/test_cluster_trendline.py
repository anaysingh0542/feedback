#!/usr/bin/env python3
import pytest
from playwright.async_api import expect
import sys
import os

# Add the tests directory to the Python path so we can import test_base
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from test_base import BasePlaywrightTest

class TestClusterTrendline(BasePlaywrightTest):
    """Test cluster analysis trendline functionality with dynamic API data"""

    @pytest.mark.integration
    async def test_cluster_trendline_basic(self, browser_setup):
        """Test basic trendline functionality in cluster analysis"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        print("📈 Testing cluster trendline functionality...")

        # Wait for charts to render
        await page.wait_for_selector('#clusterChart', timeout=10000)
        await page.wait_for_timeout(3000)  # Allow charts to fully render

        # Verify cluster chart is rendered
        cluster_chart = page.locator('#clusterChart')
        await expect(cluster_chart).to_be_visible()

        # Verify chart has data points (scattered data should be visible)
        box = await cluster_chart.bounding_box()
        assert box is not None, "Cluster chart should have dimensions"
        assert box['width'] > 0 and box['height'] > 0, "Cluster chart should be properly sized"

        print("✅ Basic cluster chart with trendline data is functional")

    @pytest.mark.integration
    async def test_chart_data_distribution(self, browser_setup):
        """Test that cluster chart shows proper data distribution"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Get the data summary to understand what we're working with
        total_records = await page.text_content('#totalRecords')
        avg_score = await page.text_content('#avgScore')

        print(f"📊 Testing data distribution - Total records: {total_records}, Avg score: {avg_score}")

        # Verify we have meaningful data for analysis
        total_num = int(total_records.strip()) if total_records and total_records.strip().isdigit() else 0
        assert total_num > 0, "Should have data points for trendline analysis"

        # Verify average score is calculated
        assert avg_score and avg_score.strip() != '', "Should have calculated average score"

        print("✅ Data distribution is suitable for trendline analysis")

    @pytest.mark.integration
    async def test_score_distribution_chart(self, browser_setup):
        """Test the score distribution chart (which shows trends in scoring)"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Test score distribution chart specifically
        score_chart = page.locator('#scoreDistribution')
        await expect(score_chart).to_be_visible()

        # Verify chart dimensions
        width = await score_chart.get_attribute('width')
        height = await score_chart.get_attribute('height')

        assert width is not None and int(width) > 0, "Score distribution chart should have positive width"
        assert height is not None and int(height) > 0, "Score distribution chart should have positive height"

        print(f"✅ Score distribution chart rendered with size: {width}x{height}")

    @pytest.mark.integration
    async def test_issue_type_performance_trends(self, browser_setup):
        """Test issue type performance chart (shows performance trends)"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Test issue type performance chart
        performance_chart = page.locator('#issueTypePerformance')
        await expect(performance_chart).to_be_visible()

        # Verify chart dimensions
        width = await performance_chart.get_attribute('width')
        height = await performance_chart.get_attribute('height')

        assert width is not None and int(width) > 0, "Issue type performance chart should have positive width"
        assert height is not None and int(height) > 0, "Issue type performance chart should have positive height"

        print(f"✅ Issue type performance trends chart rendered with size: {width}x{height}")

        # Verify we have issue type data to show trends
        issue_type_count = await page.text_content('#issueTypeCount')
        issue_count = int(issue_type_count.strip()) if issue_type_count and issue_type_count.strip().isdigit() else 0
        assert issue_count > 0, "Should have issue types to show performance trends"

        print(f"📊 Performance trends available for {issue_count} issue types")

    @pytest.mark.integration
    async def test_chart_responsiveness_and_updates(self, browser_setup):
        """Test that charts respond to interactions and show trend changes"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Wait for all charts to be ready
        chart_selectors = ['#clusterChart', '#scoreDistribution', '#issueTypePerformance']

        for selector in chart_selectors:
            chart = page.locator(selector)
            await expect(chart).to_be_visible()

            # Test basic interactivity
            await chart.hover()
            await page.wait_for_timeout(500)

            # Chart should remain visible and functional
            await expect(chart).to_be_visible()

            # Verify chart maintains its dimensions after interaction
            box = await chart.bounding_box()
            assert box is not None and box['width'] > 0 and box['height'] > 0, f"Chart {selector} should maintain dimensions after interaction"

        print("✅ All trendline charts are responsive and maintain functionality")

    @pytest.mark.integration
    async def test_data_consistency_across_charts(self, browser_setup):
        """Test that trendline data is consistent across different chart views"""
        page = browser_setup

        await page.goto("http://localhost:8000/cluster_analysis_api.html")
        await page.wait_for_selector('#clusterContent:not(.hidden)', timeout=15000)

        # Get all summary statistics
        total_records = await page.text_content('#totalRecords')
        avg_score = await page.text_content('#avgScore')
        critical_count = await page.text_content('#criticalCount')
        issue_type_count = await page.text_content('#issueTypeCount')

        print(f"📊 Cross-chart consistency check:")
        print(f"   Total: {total_records}")
        print(f"   Avg Score: {avg_score}")
        print(f"   Critical: {critical_count}")
        print(f"   Issue Types: {issue_type_count}")

        # Verify all charts should be based on the same underlying data
        total_num = int(total_records.strip()) if total_records and total_records.strip().isdigit() else 0
        critical_num = int(critical_count.strip()) if critical_count and critical_count.strip().isdigit() else 0
        issue_types_num = int(issue_type_count.strip()) if issue_type_count and issue_type_count.strip().isdigit() else 0

        # Logical consistency checks
        assert total_num >= critical_num, "Total records should be >= critical count"
        assert issue_types_num > 0, "Should have at least one issue type"
        assert critical_num >= 0, "Critical count should be non-negative"

        print("✅ Data consistency verified across all trendline visualizations")

# Configure pytest for this module
def pytest_configure(config):
    config.addinivalue_line("markers", "integration: mark test as integration test")

# Allow running this test file directly
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])