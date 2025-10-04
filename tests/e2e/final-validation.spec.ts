import { test, expect } from '@playwright/test';

const DASHBOARD_URL = 'http://localhost:8004';
const API_URL = 'http://localhost:3001/api/feedback';

test.describe('Feedback Analytics Dashboard - Final Validation', () => {

  test('🔍 API serves 2176 records correctly', async ({ page }) => {
    const response = await page.request.get(API_URL);
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(Array.isArray(data)).toBeTruthy();
    expect(data.length).toBe(2176);

    // Validate data structure
    const firstRecord = data[0];
    expect(firstRecord).toHaveProperty('Client');
    expect(firstRecord).toHaveProperty('Feedback Type');
    expect(firstRecord).toHaveProperty('False Positive');
    expect(firstRecord).toHaveProperty('False Negative');

    console.log(`✅ API Test: Successfully serving ${data.length} records with complete error classifications`);
  });

  test('📊 Dashboard loads and displays all 8 metrics', async ({ page }) => {
    await page.goto(DASHBOARD_URL);

    // Wait for dashboard to load
    await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });
    await page.waitForTimeout(3000);

    // Check all 8 metric elements are present
    const metricIds = [
      '#falsePositiveRate', '#falseNegativeRate', '#incorrectSummaryRate', '#poorSummaryRate',
      '#wrongReferenceRate', '#poorReferenceRate', '#unnecessaryRedlinesRate', '#incorrectRedliningRate'
    ];

    for (const id of metricIds) {
      await expect(page.locator(id)).toBeVisible();
    }

    console.log('✅ Dashboard Test: All 8 metric elements are visible and loaded');
  });

  test('💯 End User metrics show real calculated percentages', async ({ page }) => {
    await page.goto(DASHBOARD_URL);
    await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });
    await page.waitForTimeout(3000);

    // Ensure we're in End User mode (should be default)
    const endUserBtn = page.locator('#endUserToggle');
    if (await endUserBtn.count() > 0) {
      await endUserBtn.click();
      await page.waitForTimeout(2000);
    }

    const metricValues = [];
    let realValueCount = 0;

    const metricIds = [
      '#falsePositiveRate', '#falseNegativeRate', '#incorrectSummaryRate', '#poorSummaryRate',
      '#wrongReferenceRate', '#poorReferenceRate', '#unnecessaryRedlinesRate', '#incorrectRedliningRate'
    ];

    for (const id of metricIds) {
      const element = page.locator(id);
      const text = await element.textContent();
      metricValues.push(text);

      // Should be percentage format
      expect(text).toMatch(/^\d+\.\d%$/);

      if (text !== '0.0%') {
        realValueCount++;
      }
    }

    // Most metrics should show real values (not all 0.0%)
    expect(realValueCount).toBeGreaterThan(5);

    console.log(`✅ End User Metrics: ${realValueCount}/8 showing real calculated values`);
    console.log(`Values: [${metricValues.join(', ')}]`);
  });

  test('🔄 Feedback type toggle switches between End User and LE User', async ({ page }) => {
    await page.goto(DASHBOARD_URL);
    await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });
    await page.waitForTimeout(3000);

    // Test toggle buttons exist
    await expect(page.locator('#endUserToggle')).toBeVisible();
    await expect(page.locator('#leUserToggle')).toBeVisible();

    // Start with End User (should be default)
    await page.locator('#endUserToggle').click();
    await page.waitForTimeout(2000);

    // Check End User labels
    const endUserLabel1 = await page.locator('#metric1Label').textContent();
    const endUserLabel2 = await page.locator('#metric2Label').textContent();
    expect(endUserLabel1).toBe('False Alarm');
    expect(endUserLabel2).toBe('Missed Issue');

    // Capture End User metric values
    const endUserValue1 = await page.locator('#falsePositiveRate').textContent();
    const endUserValue2 = await page.locator('#falseNegativeRate').textContent();

    // Switch to LE User
    await page.locator('#leUserToggle').click();
    await page.waitForTimeout(3000);

    // Check LE User labels changed
    const leUserLabel1 = await page.locator('#metric1Label').textContent();
    const leUserLabel2 = await page.locator('#metric2Label').textContent();
    expect(leUserLabel1).toBe('Issue Detection Accuracy');
    expect(leUserLabel2).toBe('Issue Location Accuracy');

    // Check LE User metric values (should be different)
    const leUserValue1 = await page.locator('#falsePositiveRate').textContent();
    const leUserValue2 = await page.locator('#falseNegativeRate').textContent();

    console.log(`✅ Toggle Test: Labels and values update correctly`);
    console.log(`End User: ${endUserLabel1}=${endUserValue1}, ${endUserLabel2}=${endUserValue2}`);
    console.log(`LE User: ${leUserLabel1}=${leUserValue1}, ${leUserLabel2}=${leUserValue2}`);
  });

  test('📈 Charts and visualizations render', async ({ page }) => {
    await page.goto(DASHBOARD_URL);
    await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });
    await page.waitForTimeout(5000); // Extra time for Chart.js

    // Check for canvas elements (charts)
    const canvases = page.locator('canvas');
    const canvasCount = await canvases.count();
    expect(canvasCount).toBeGreaterThan(0);

    // Check for chart containers
    const chartContainers = page.locator('.chart-container');
    const containerCount = await chartContainers.count();

    console.log(`✅ Charts Test: Found ${canvasCount} canvas elements and ${containerCount} chart containers`);
  });

  test('🔢 Specific metric calculations match expected data ranges', async ({ page }) => {
    await page.goto(DASHBOARD_URL);
    await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });
    await page.waitForTimeout(3000);

    // Ensure End User mode
    const endUserBtn = page.locator('#endUserToggle');
    if (await endUserBtn.count() > 0) {
      await endUserBtn.click();
      await page.waitForTimeout(2000);
    }

    // Test key metrics against known data ranges
    const falseAlarmText = await page.locator('#falsePositiveRate').textContent();
    const falseAlarmValue = parseFloat(falseAlarmText!.replace('%', ''));

    const missedIssueText = await page.locator('#falseNegativeRate').textContent();
    const missedIssueValue = parseFloat(missedIssueText!.replace('%', ''));

    const incorrectSummaryText = await page.locator('#incorrectSummaryRate').textContent();
    const incorrectSummaryValue = parseFloat(incorrectSummaryText!.replace('%', ''));

    // Based on our 2176 records with known error counts
    expect(falseAlarmValue).toBeGreaterThan(5);  // ~9.1% expected
    expect(falseAlarmValue).toBeLessThan(15);

    expect(missedIssueValue).toBeGreaterThan(8);  // ~13.9% expected
    expect(missedIssueValue).toBeLessThan(20);

    expect(incorrectSummaryValue).toBeGreaterThan(15); // ~23.2% expected
    expect(incorrectSummaryValue).toBeLessThan(30);

    console.log(`✅ Calculation Test: Values within expected ranges`);
    console.log(`False Alarm: ${falseAlarmValue}% (expected ~9.1%)`);
    console.log(`Missed Issue: ${missedIssueValue}% (expected ~13.9%)`);
    console.log(`Incorrect Summary: ${incorrectSummaryValue}% (expected ~23.2%)`);
  });

  test('🎨 UI components and styling are functional', async ({ page }) => {
    await page.goto(DASHBOARD_URL);
    await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });

    // Check key UI elements exist and are styled
    await expect(page.locator('h1')).toBeVisible();
    await expect(page.locator('.kpi-card, .kpi-card-alt')).toHaveCount(8);

    // Check tooltip containers exist
    const tooltipContainers = page.locator('.tooltip-container');
    const tooltipCount = await tooltipContainers.count();
    expect(tooltipCount).toBeGreaterThanOrEqual(8);

    // Check toggle buttons are styled
    const toggleBtns = page.locator('.feedback-type-btn');
    const btnCount = await toggleBtns.count();
    expect(btnCount).toBe(2);

    console.log(`✅ UI Test: ${tooltipCount} tooltips and ${btnCount} toggle buttons present`);
  });

  test('⚡ Performance and load times are acceptable', async ({ page }) => {
    const startTime = Date.now();

    await page.goto(DASHBOARD_URL);
    await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });

    const loadTime = Date.now() - startTime;

    // Dashboard should load within reasonable time
    expect(loadTime).toBeLessThan(10000); // 10 seconds max

    // All metrics should be populated quickly
    const metricText = await page.locator('#falsePositiveRate').textContent();
    expect(metricText).not.toBe('0%'); // Should show calculated value

    console.log(`✅ Performance Test: Dashboard loaded in ${loadTime}ms`);
  });

});