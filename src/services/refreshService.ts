// src/services/refreshService.ts
import { getActiveTenants } from './tenantService';
import { sirionApiClient } from './sirionApiClient';
import { parseExcelFile } from './excelParserService';
import { replaceFeedbackRecords } from './feedbackService';
import { Tenant } from '@prisma/client';
async function refreshTenant(tenant: Tenant) {
  console.log(`Starting refresh for tenant: ${tenant.name} (ID: ${tenant.id})`);
  try {
    // 1) Fetch and save Excel files for both feedback types
    const [endUserFilePath, leUserFilePath] = await Promise.all([
      sirionApiClient.fetchFeedbackFile(tenant, 1),
      sirionApiClient.fetchFeedbackFile(tenant, 2),
    ]);

    // 2) Parse Excel files into JSON arrays and tag with feedbackType
    const endUserData = parseExcelFile(endUserFilePath).map(record => ({ ...record, feedbackType: 1 }));
    const leUserData = parseExcelFile(leUserFilePath).map(record => ({ ...record, feedbackType: 2 }));

    // 3) Combine and persist to DB (sanitization happens inside feedbackService)
    const allFeedbackData = [...endUserData, ...leUserData] as any[];
    await replaceFeedbackRecords(tenant.id, allFeedbackData as any);

    console.log(`✅ Successfully refreshed data for tenant: ${tenant.name}`);
    return { status: 'fulfilled', tenant: tenant.name } as const;
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    console.error(`❌ FAILED to refresh data for tenant: ${tenant.name}`, message);
    return { status: 'rejected', tenant: tenant.name, reason: message } as const;
  }
}

/**
 * Orchestrates the entire data refresh process for all active tenants (Excel pipeline).
 */
export async function refreshAllTenantsData(): Promise<void> {
  console.log('--- MASTER REFRESH PROCESS STARTED (EXCEL PIPELINE) ---');

  let tenants: Tenant[] = [];
  try {
    tenants = await getActiveTenants();
    if (tenants.length === 0) {
      console.log('No active tenants found. Ending refresh process.');
      return;
    }
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    console.error('CRITICAL: Could not fetch tenants from database. Aborting refresh process.', message);
    return;
  }

  const refreshPromises = tenants.map((t) => refreshTenant(t));
  const results = await Promise.allSettled(refreshPromises);

  console.log('--- MASTER REFRESH PROCESS FINISHED ---');

  let successful = 0;
  let failed = 0;
  results.forEach(result => {
    if (result.status === 'fulfilled') {
      if (result.value.status === 'fulfilled') {
        successful++;
      } else {
        failed++;
        console.log(`- Tenant ${result.value.tenant} failed: ${result.value.reason}`);
      }
    } else {
      failed++;
      console.log(`- An unexpected error occurred: ${result.reason}`);
    }
  });
  console.log(`Summary: ${successful} tenants refreshed successfully, ${failed} failed.`);
}
