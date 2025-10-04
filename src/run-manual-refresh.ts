// src/run-manual-refresh.ts
import { refreshAllTenantsData } from './services/refreshService';
import { prisma } from './lib/prisma';

async function run() {
  console.log('--- TRIGGERING MANUAL DATA REFRESH ---');
  try {
    await refreshAllTenantsData();
    console.log('--- MANUAL DATA REFRESH COMPLETED SUCCESSFULLY ---');
  } catch (error) {
    console.error('--- MANUAL DATA REFRESH FAILED ---', error);
  } finally {
    // Ensure the database connection is closed so the script can exit.
    await prisma.$disconnect();
  }
}

run();
