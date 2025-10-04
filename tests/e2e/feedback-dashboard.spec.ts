import { test, expect, Page } from '@playwright/test';

const DASHBOARD_URL = 'http://localhost:8004';
const API_URL = 'http://localhost:3001/api/feedback';

// Helper function to get numeric text from elements
async function getNumberText(page: Page, selector: string): Promise<number> {
  const text = await page.locator(selector).textContent();
  const match = text?.match(/[\d.]+/);
  return match ? parseFloat(match[0]) : 0;
}

// Helper function to wait for data to load
async function waitForDataLoad(page: Page) {
  // Wait for specific metric elements to be visible
  await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });
  await page.waitForTimeout(2000); // Allow for API calls and calculations
}

test.describe('Feedback Analytics Dashboard', () => {

  test.beforeEach(async ({ page }) => {
    // Navigate to dashboard and wait for initial load
    await page.goto(DASHBOARD_URL, { waitUntil: 'domcontentloaded' });
    await waitForDataLoad(page);
  });

  test('loads successfully with all key components visible', async ({ page }) => {
    // Check page title
    await expect(page).toHaveTitle(/Feedback Dashboard/);

    // Check main heading
    await expect(page.locator('h1')).toContainText('Feedback Analytics Dashboard');

    // Check feedback type toggle
    await expect(page.locator('#feedbackTypeToggle')).toBeVisible();

    // Check that we have 8 KPI cards (with classes kpi-card and kpi-card-alt)
    const kpiCards = page.locator('.kpi-card, .kpi-card-alt');
    await expect(kpiCards).toHaveCount(8);

    // Check specific metric elements exist
    await expect(page.locator('#falsePositiveRate')).toBeVisible();
    await expect(page.locator('#falseNegativeRate')).toBeVisible();
    await expect(page.locator('#incorrectSummaryRate')).toBeVisible();
    await expect(page.locator('#incorrectRedliningRate')).toBeVisible();
  });

  test('API returns expected data structure with 2176 records', async ({ page }) => {
    // Test API directly
    const response = await page.request.get(API_URL);
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(Array.isArray(data)).toBeTruthy();
    expect(data.length).toBe(2176);

    // Check that records have expected fields
    const firstRecord = data[0];
    expect(firstRecord).toHaveProperty('Client');
    expect(firstRecord).toHaveProperty('Feedback Type');
    expect(firstRecord).toHaveProperty('False Positive');
    expect(firstRecord).toHaveProperty('False Negative');
    expect(firstRecord).toHaveProperty('Issue/Non-Issue');
  });

  test('displays correct data breakdown in dashboard summary', async ({ page }) => {
    // Check total records display
    const totalElement = await page.locator('[data-testid="total-records"]').textContent();
    expect(totalElement).toContain('2,176');

    // Check client breakdown
    const ibmgnCount = await page.locator('[data-testid="ibmgn-count"]').textContent();
    const dxcCount = await page.locator('[data-testid="dxc-count"]').textContent();

    // Should show IBMGN: 1661, DXC: 515 (based on our data)
    expect(ibmgnCount).toContain('1,661');
    expect(dxcCount).toContain('515');
  });

  test('End User metrics display real percentages (not 0.0%)', async ({ page }) => {
    // Ensure we're on End User view (Type 1)
    const toggle = page.locator('#feedbackTypeToggle');
    if (await toggle.textContent() !== 'End User Feedback') {
      await toggle.click();
      await waitForDataLoad(page);
    }

    // Get all metric values
    const metricCards = page.locator('.metric-card');

    for (let i = 0; i < 8; i++) {
      const card = metricCards.nth(i);
      const valueElement = card.locator('.text-3xl');
      const value = await valueElement.textContent();

      // None should be 0.0% - all should have real calculated values
      expect(value).not.toBe('0.0%');
      expect(value).toMatch(/^\d+\.\d%$/); // Format: X.X%

      const numericValue = parseFloat(value!.replace('%', ''));
      expect(numericValue).toBeGreaterThan(0);
      expect(numericValue).toBeLessThan(100);
    }
  });

  test('End User metrics show correct labels', async ({ page }) => {
    // Ensure we're on End User view
    const toggle = page.locator('#feedbackTypeToggle');
    if (await toggle.textContent() !== 'End User Feedback') {
      await toggle.click();
      await waitForDataLoad(page);
    }

    // Check specific metric labels (in order)
    const expectedLabels = [
      'False Alarm',
      'Missed Issue',
      'Incorrect Summary',
      'Partially Incorrect Summary',
      'Incorrect Location',
      'Partially Incorrect Location',
      'Partially Correct Redlining',
      'Incorrect Redlining'
    ];

    const metricCards = page.locator('.metric-card');

    for (let i = 0; i < expectedLabels.length; i++) {
      const card = metricCards.nth(i);
      const labelElement = card.locator('.text-sm');
      await expect(labelElement).toContainText(expectedLabels[i]);
    }
  });

  test('LE User metrics display complex business calculations', async ({ page }) => {
    // Switch to LE User view (Type 2)
    const toggle = page.locator('#feedbackTypeToggle');
    await toggle.click();
    await waitForDataLoad(page);

    // Verify toggle shows LE User
    await expect(toggle).toContainText('LE User Feedback');

    // Check that metrics show different values than End User
    const metricCards = page.locator('.metric-card');

    for (let i = 0; i < 8; i++) {
      const card = metricCards.nth(i);
      const valueElement = card.locator('.text-3xl');
      const value = await valueElement.textContent();

      // Should show calculated percentages
      expect(value).toMatch(/^\d+\.\d%$/);

      const numericValue = parseFloat(value!.replace('%', ''));
      expect(numericValue).toBeGreaterThanOrEqual(0);
      expect(numericValue).toBeLessThanOrEqual(100);
    }
  });

  test('LE User metrics show correct labels', async ({ page }) => {
    // Switch to LE User view
    const toggle = page.locator('#feedbackTypeToggle');
    await toggle.click();
    await waitForDataLoad(page);

    // Check LE User specific metric labels
    const expectedLabels = [
      'Issue Detection Accuracy',
      'Issue Location Accuracy',
      'Issue Summary Accuracy',
      'Redlining Accuracy',
      'Partially Incorrect Issue Location Accuracy',
      'Partially Incorrect Issue Summary Accuracy',
      'Partially Correct Redlining',
      'Partially Incorrect Redlining Accuracy'
    ];

    const metricCards = page.locator('.metric-card');

    for (let i = 0; i < expectedLabels.length; i++) {
      const card = metricCards.nth(i);
      const labelElement = card.locator('.text-sm');
      await expect(labelElement).toContainText(expectedLabels[i]);
    }
  });

  test('feedback type switching updates metrics dynamically', async ({ page }) => {
    // Start with End User view
    let toggle = page.locator('#feedbackTypeToggle');
    if (await toggle.textContent() !== 'End User Feedback') {
      await toggle.click();
      await waitForDataLoad(page);
    }

    // Capture End User values
    const endUserValues = [];
    const metricCards = page.locator('.metric-card');

    for (let i = 0; i < 8; i++) {
      const card = metricCards.nth(i);
      const valueElement = card.locator('.text-3xl');
      const value = await valueElement.textContent();
      endUserValues.push(value);
    }

    // Switch to LE User view
    await toggle.click();
    await waitForDataLoad(page);

    // Capture LE User values
    const leUserValues = [];

    for (let i = 0; i < 8; i++) {
      const card = metricCards.nth(i);
      const valueElement = card.locator('.text-3xl');
      const value = await valueElement.textContent();
      leUserValues.push(value);
    }

    // Verify values are different (different calculations)
    let differentCount = 0;
    for (let i = 0; i < 8; i++) {
      if (endUserValues[i] !== leUserValues[i]) {
        differentCount++;
      }
    }

    // At least 6 out of 8 metrics should have different values
    expect(differentCount).toBeGreaterThanOrEqual(6);
  });

  test('tooltips display calculation explanations', async ({ page }) => {
    // Test tooltip for first metric card
    const firstCard = page.locator('.metric-card').first();
    const tooltipTrigger = firstCard.locator('[data-tooltip]');

    // Hover to show tooltip
    await tooltipTrigger.hover();

    // Wait for tooltip to appear
    await page.waitForTimeout(500);

    // Check that tooltip content appears (implementation may vary)
    // This tests the tooltip infrastructure exists
    const tooltip = await tooltipTrigger.getAttribute('data-tooltip');
    expect(tooltip).toBeTruthy();
    expect(tooltip!.length).toBeGreaterThan(10);
  });

  test('charts render correctly with data', async ({ page }) => {
    // Wait for Chart.js to load and render
    await page.waitForTimeout(2000);

    // Check that chart canvases exist
    const charts = page.locator('canvas[id$="Chart"]');
    await expect(charts).toHaveCount(4); // Assuming 4 charts

    // Check specific chart IDs
    await expect(page.locator('#issueTypeChart')).toBeVisible();
    await expect(page.locator('#errorTypeChart')).toBeVisible();
    await expect(page.locator('#clientChart')).toBeVisible();
    await expect(page.locator('#timeChart')).toBeVisible();
  });

  test('responsive design works on mobile viewport', async ({ page }) => {
    // Test mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    await page.reload();
    await waitForDataLoad(page);

    // Check that key elements are still visible
    await expect(page.locator('h1')).toBeVisible();
    await expect(page.locator('#feedbackTypeToggle')).toBeVisible();
    await expect(page.locator('.metric-card')).toHaveCount(8);

    // Check that layout adapts (this depends on your CSS implementation)
    const container = page.locator('#metricsContainer');
    await expect(container).toBeVisible();
  });

  test('dashboard handles API errors gracefully', async ({ page }) => {
    // Block the API request to simulate failure
    await page.route(API_URL, route => route.abort());

    // Reload page
    await page.reload();

    // Should show error state or loading state
    const loadingElement = page.locator('#loadingIndicator');
    const errorElement = page.locator('.error-message');

    // Either loading should be visible or error message should appear
    const hasLoading = await loadingElement.isVisible();
    const hasError = await errorElement.isVisible();

    expect(hasLoading || hasError).toBeTruthy();
  });

  test('specific metric calculations match expected business logic', async ({ page }) => {
    // Test specific known values based on our data
    // This is a regression test to ensure calculations don't change unexpectedly

    // End User False Alarm should be ~9.1% (190/2099)
    const toggle = page.locator('#feedbackTypeToggle');
    if (await toggle.textContent() !== 'End User Feedback') {
      await toggle.click();
      await waitForDataLoad(page);
    }

    const falseAlarmCard = page.locator('.metric-card').first();
    const falseAlarmValue = await falseAlarmCard.locator('.text-3xl').textContent();
    const falseAlarmPercent = parseFloat(falseAlarmValue!.replace('%', ''));

    // Should be approximately 9.1% (allowing for small rounding differences)
    expect(falseAlarmPercent).toBeGreaterThan(8.5);
    expect(falseAlarmPercent).toBeLessThan(9.5);
  });

});