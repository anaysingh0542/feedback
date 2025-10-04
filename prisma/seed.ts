import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();

async function main() {
  // IMPORTANT: Replace placeholder values with real credentials before running the seed.
  const tenants = [
    {
      name: 'DXC',
      apiBaseUrl: process.env.DXC_BASE_URL || 'https://REPLACE_DXC_BASE_URL',
      clientId: process.env.DXC_CLIENT_ID || 'REPLACE_DXC_CLIENT_ID',
      clientSecret: process.env.DXC_CLIENT_SECRET || 'REPLACE_DXC_CLIENT_SECRET',
    },
    {
      name: 'IBMGN',
      apiBaseUrl: process.env.IBMGN_BASE_URL || 'https://REPLACE_IBMGN_BASE_URL',
      clientId: process.env.IBMGN_CLIENT_ID || 'REPLACE_IBMGN_CLIENT_ID',
      clientSecret: process.env.IBMGN_CLIENT_SECRET || 'REPLACE_IBMGN_CLIENT_SECRET',
    },
  ];

  for (const t of tenants) {
    const existing = await prisma.tenant.findFirst({ where: { name: t.name } });
    if (existing) {
      await prisma.tenant.update({
        where: { id: existing.id },
        data: {
          apiBaseUrl: t.apiBaseUrl,
          clientId: t.clientId,
          clientSecret: t.clientSecret,
        },
      });
      console.log(`Updated tenant: ${t.name}`);
    } else {
      await prisma.tenant.create({ data: t });
      console.log(`Created tenant: ${t.name}`);
    }
  }

  console.log('Seeding complete.');
}

main()
  .catch((e) => {
    console.error('Seeding failed:', e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
