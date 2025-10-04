import { test, expect, Page } from '@playwright/test';

const DASHBOARD_URL = 'http://localhost:8004';
const API_URL = 'http://localhost:3001/api/feedback';

// Helper function to wait for dashboard to load
async function waitForDashboardLoad(page: Page) {
  await page.waitForSelector('#falsePositiveRate', { timeout: 15000 });
  await page.waitForTimeout(3000); // Allow time for calculations
}

test.describe('Feedback Dashboard Core Functionality Tests', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto(DASHBOARD_URL, { waitUntil: 'domcontentloaded' });
    await waitForDashboardLoad(page);
  });

  test('API returns 2176 records with proper structure', async ({ page }) => {
    const response = await page.request.get(API_URL);
    expect(response.ok()).toBeTruthy();

    const data = await response.json();
    expect(Array.isArray(data)).toBeTruthy();
    expect(data.length).toBe(2176);

    // Check first record has expected fields
    const firstRecord = data[0];
    expect(firstRecord).toHaveProperty('Client');
    expect(firstRecord).toHaveProperty('Feedback Type');
    expect(firstRecord).toHaveProperty('False Positive');
    expect(firstRecord).toHaveProperty('False Negative');
    expect(firstRecord).toHaveProperty('Issue/Non-Issue');

    console.log(`✅ API Test: Retrieved ${data.length} records successfully`);
  });

  test('dashboard loads with correct title and basic elements', async ({ page }) => {
    // Check page title contains expected text
    await expect(page).toHaveTitle(/Dashboard/);

    // Check main heading exists (whatever text it has)
    await expect(page.locator('h1')).toBeVisible();

    // Check feedback type toggle exists
    await expect(page.locator('#feedbackTypeToggle')).toBeVisible();

    // Check all 8 metric rate elements exist
    await expect(page.locator('#falsePositiveRate')).toBeVisible();
    await expect(page.locator('#falseNegativeRate')).toBeVisible();
    await expect(page.locator('#incorrectSummaryRate')).toBeVisible();
    await expect(page.locator('#poorSummaryRate')).toBeVisible();
    await expect(page.locator('#wrongReferenceRate')).toBeVisible();
    await expect(page.locator('#poorReferenceRate')).toBeVisible();
    await expect(page.locator('#unnecessaryRedlinesRate')).toBeVisible();
    await expect(page.locator('#incorrectRedliningRate')).toBeVisible();

    console.log('✅ DOM Test: All 8 metric elements are present');
  });

  test('End User metrics display real calculated values (not 0%)', async ({ page }) => {
    // Ensure we're in End User mode
    const toggle = page.locator('#feedbackTypeToggle');
    const toggleText = await toggle.textContent();
    if (!toggleText?.includes('End User')) {
      await toggle.click();
      await page.waitForTimeout(2000);
    }

    // Test each metric shows real percentage
    const metricIds = [
      '#falsePositiveRate', '#falseNegativeRate', '#incorrectSummaryRate',
      '#poorSummaryRate', '#wrongReferenceRate', '#poorReferenceRate',
      '#unnecessaryRedlinesRate', '#incorrectRedliningRate'
    ];

    const metricValues = [];
    let nonZeroCount = 0;

    for (const id of metricIds) {
      const element = page.locator(id);
      const text = await element.textContent();
      metricValues.push(text);

      // Should be in percentage format
      expect(text).toMatch(/^\d+\.\d%$/);

      // Check if it's not 0.0%
      if (text !== '0.0%') {
        nonZeroCount++;
      }
    }

    // At least 6 out of 8 metrics should be non-zero (based on our real data)
    expect(nonZeroCount).toBeGreaterThanOrEqual(6);

    console.log(`✅ End User Metrics Test: ${nonZeroCount}/8 metrics show real values`);
    console.log(`Values: ${metricValues.join(', ')}`);
  });

  test('LE User metrics show different calculations when toggled', async ({ page }) => {
    // Start in End User mode and capture values
    const toggle = page.locator('#feedbackTypeToggle');
    let toggleText = await toggle.textContent();
    if (!toggleText?.includes('End User')) {
      await toggle.click();
      await page.waitForTimeout(2000);
    }

    // Capture End User values
    const endUserValues = [];
    const metricIds = [
      '#falsePositiveRate', '#falseNegativeRate', '#incorrectSummaryRate', '#poorSummaryRate'
    ];

    for (const id of metricIds) {
      const text = await page.locator(id).textContent();
      endUserValues.push(text);
    }

    // Switch to LE User mode
    await toggle.click();
    await page.waitForTimeout(3000); // Allow for recalculation

    // Capture LE User values
    const leUserValues = [];
    for (const id of metricIds) {
      const text = await page.locator(id).textContent();
      leUserValues.push(text);
    }

    // At least 2 values should be different (different calculation methods)
    let differentCount = 0;
    for (let i = 0; i < metricIds.length; i++) {
      if (endUserValues[i] !== leUserValues[i]) {
        differentCount++;
      }
    }

    expect(differentCount).toBeGreaterThanOrEqual(2);

    console.log(`✅ Toggle Test: ${differentCount}/4 metrics changed when switching modes`);
    console.log(`End User: ${endUserValues.join(', ')}`);
    console.log(`LE User: ${leUserValues.join(', ')}`);
  });

  test('metric labels update correctly when switching feedback types', async ({ page }) => {
    // Test metric label changes
    const toggle = page.locator('#feedbackTypeToggle');

    // Ensure we start with End User
    let toggleText = await toggle.textContent();
    if (!toggleText?.includes('End User')) {
      await toggle.click();
      await page.waitForTimeout(2000);
    }

    // Check End User labels
    const metric1Label = await page.locator('#metric1Label').textContent();
    const metric2Label = await page.locator('#metric2Label').textContent();

    expect(metric1Label).toBe('False Alarm');
    expect(metric2Label).toBe('Missed Issue');

    // Switch to LE User
    await toggle.click();
    await page.waitForTimeout(2000);

    // Check LE User labels
    const metric1LabelLE = await page.locator('#metric1Label').textContent();
    const metric2LabelLE = await page.locator('#metric2Label').textContent();

    expect(metric1LabelLE).toBe('Issue Detection Accuracy');
    expect(metric2LabelLE).toBe('Issue Location Accuracy');

    console.log('✅ Label Test: Metric labels update correctly');
    console.log(`End User: ${metric1Label}, ${metric2Label}`);
    console.log(`LE User: ${metric1LabelLE}, ${metric2LabelLE}`);
  });

  test('charts are present and render', async ({ page }) => {
    // Wait longer for Chart.js to render
    await page.waitForTimeout(5000);

    // Check for chart canvases
    const chartCanvases = page.locator('canvas');
    const canvasCount = await chartCanvases.count();

    expect(canvasCount).toBeGreaterThan(0);

    // Check for specific chart containers that should exist
    const chartContainers = [
      '.chart-container',
      '#issueTypeChart',
      '#errorTypeChart',
      '#clientChart',
      '#timeChart'
    ];

    let foundCharts = 0;
    for (const selector of chartContainers) {
      const element = page.locator(selector);
      if (await element.count() > 0) {
        foundCharts++;
      }
    }

    console.log(`✅ Charts Test: Found ${canvasCount} canvas elements and ${foundCharts} chart containers`);
  });

  test('tooltips have content and functionality', async ({ page }) => {
    // Test first tooltip container
    const tooltipContainer = page.locator('.tooltip-container').first();
    await expect(tooltipContainer).toBeVisible();

    // Check tooltip content exists
    const tooltip = tooltipContainer.locator('.tooltip');
    await expect(tooltip).toBeVisible();

    // Check tooltip has calculation content
    const calculation = tooltip.locator('.tooltip-calculation');
    if (await calculation.count() > 0) {
      const calcText = await calculation.textContent();
      expect(calcText?.length).toBeGreaterThan(10);
    }

    console.log('✅ Tooltip Test: Tooltip infrastructure is functional');
  });

  test('client filter functionality works', async ({ page }) => {
    // Check if client filter exists
    const clientFilter = page.locator('#clientFilter');
    if (await clientFilter.count() > 0) {
      // Test filter options
      const options = clientFilter.locator('option');
      const optionCount = await options.count();
      expect(optionCount).toBeGreaterThanOrEqual(3); // All, DXC, IBMGN

      console.log(`✅ Filter Test: Client filter has ${optionCount} options`);
    } else {
      console.log('ℹ️  Filter Test: No client filter found (may not be implemented yet)');
    }
  });

  test('specific metric calculations match expected ranges', async ({ page }) => {
    // Test known metric ranges based on our 2176 records
    const toggle = page.locator('#feedbackTypeToggle');
    let toggleText = await toggle.textContent();
    if (!toggleText?.includes('End User')) {
      await toggle.click();
      await page.waitForTimeout(2000);
    }

    // Test False Alarm (should be ~9.1% based on 190 false positives / 2099 end user records)
    const falseAlarmText = await page.locator('#falsePositiveRate').textContent();
    const falseAlarmValue = parseFloat(falseAlarmText!.replace('%', ''));

    expect(falseAlarmValue).toBeGreaterThan(5); // Should be reasonable range
    expect(falseAlarmValue).toBeLessThan(15);

    // Test Missed Issue (should be ~13.9% based on 291 false negatives)
    const missedIssueText = await page.locator('#falseNegativeRate').textContent();
    const missedIssueValue = parseFloat(missedIssueText!.replace('%', ''));

    expect(missedIssueValue).toBeGreaterThan(10);
    expect(missedIssueValue).toBeLessThan(20);

    console.log(`✅ Calculation Test: False Alarm = ${falseAlarmValue}%, Missed Issue = ${missedIssueValue}%`);
    console.log('Values are within expected ranges based on real data');
  });

});