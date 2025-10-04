// src/services/tenantService.ts
import { prisma } from '../lib/prisma';
import { Tenant } from '@prisma/client';

export async function getActiveTenants(): Promise<Tenant[]> {
  console.log('Fetching all active tenants from the database...');
  
  try {
    const tenants = await prisma.tenant.findMany();
    console.log(`Found ${tenants.length} tenants.`);
    return tenants;
  } catch (error) {
    console.error('Error fetching tenants:', error);
    throw new Error('Could not fetch tenants from the database.');
  }
}
