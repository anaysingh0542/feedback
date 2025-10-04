import { test, expect } from '@playwright/test';

const DASHBOARD_URL = 'http://localhost:8000/cluster_analysis.html';

// Helper to parse number text safely
async function getNumberText(page, selector: string): Promise<number> {
  const text = (await page.locator(selector).innerText()).trim();
  const num = parseInt(text, 10);
  return isNaN(num) ? 0 : num;
}

test.describe('Cluster Analysis Dashboard (API-backed)', () => {
  test('loads and renders data from API with non-zero totals', async ({ page }) => {
    await page.goto(DASHBOARD_URL, { waitUntil: 'domcontentloaded' });

    // Wait for loading spinner to disappear or content to show
    await Promise.race([
      page.locator('#clusterContent').waitFor({ state: 'visible' }),
      page.locator('#loadingState').waitFor({ state: 'hidden' })
    ]);

    // Ensure chart canvas exists
    await expect(page.locator('#clusterChart')).toBeVisible();

    // Totals should be > 0 (data seeded by backend pipeline)
    const totalRecords = await getNumberText(page, '#totalRecords');
    expect(totalRecords).toBeGreaterThan(0);

    // Average score computed
    const avgScore = await getNumberText(page, '#avgScore');
    expect(avgScore).toBeGreaterThanOrEqual(0);
    expect(avgScore).toBeLessThanOrEqual(100);
  });

  test('client filter reduces dataset for a specific client', async ({ page }) => {
    await page.goto(DASHBOARD_URL, { waitUntil: 'domcontentloaded' });
    await page.locator('#clusterContent').waitFor({ state: 'visible' });

    const before = await getNumberText(page, '#totalRecords');

    // Select a specific client (DXC)
    await page.selectOption('#clientFilter', 'DXC');

    // Wait a tick for UI update
    await page.waitForTimeout(300);

    const after = await getNumberText(page, '#totalRecords');

    // Should either be lower or equal (if data belongs mostly to DXC) but not greater than before
    expect(after).toBeLessThanOrEqual(before);
  });
});
