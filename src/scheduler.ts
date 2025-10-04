// src/scheduler.ts
import cron from 'node-cron';
import { refreshAllTenantsData } from './services/refreshService';

/**
 * Initializes and starts the background job scheduler.
 */
export function startScheduler(): void {
  console.log('Scheduler initialized.');
  
  // Schedule the master refresh job to run at the beginning of every hour.
  // Cron format: 'minute hour day-of-month month day-of-week'
  // "0 * * * *" means "at minute 0 of every hour".
  cron.schedule('0 * * * *', () => {
    console.log('Cron job triggered: Running hourly data refresh...');
    
    // We don't await this because the cron job should just fire and forget.
    // The refresh service handles its own logging and errors internally.
    refreshAllTenantsData();
  });
}
