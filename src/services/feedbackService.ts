// src/services/feedbackService.ts
import { prisma } from '../lib/prisma';
import { FeedbackRecord } from '@prisma/client';

// Type expected by the database layer (excluding id/tenantId)
type FeedbackData = Omit<FeedbackRecord, 'id' | 'tenantId'>;

// Defensive string conversion
function toStr(value: unknown): string | undefined {
  if (value === null || value === undefined) return undefined;
  if (typeof value === 'string') return value;
  return String(value);
}

// Map a raw Excel row (with human-readable headers) into our Prisma shape
function mapExcelRowToFeedbackData(row: Record<string, unknown>): FeedbackData {
  return {
    feedbackType: typeof row['feedbackType'] === 'number' ? row['feedbackType'] : 1,
    cdrId: toStr(row['CDR ID']),
    docName: toStr(row['Doc Name']),
    user: toStr(row['User']),
    dateTime: toStr(row['Date/Time']),
    type: toStr(row['Type']),
    issueName: toStr(row['Issue Name']),
    coreConditional: toStr(row['Core/Conditional']),
    issueOrNonIssue: toStr(row['Issue/Non-Issue']),
    feedbackSentiment: toStr(row['Feedback Sentiment']),
    prompt: toStr(row['Prompt']),
    // The following fields may not exist in the source file; map if present, else undefined
    issueIdentificationError: toStr(row['Issue Identification Error']),
    issueLocationError: toStr(row['Issue Location Error']),
    issueSummaryError: toStr(row['Issue Summary Error']),
    redliningError: toStr(row['Redlining Error']),
    comment: toStr(row['Comment']),
    goldenSetSummary: toStr(row['Golden Set Summary']),
    goldenSetReferences: toStr(row['Golden Set References']),
  } as FeedbackData;
}

/**
 * NEW: Sanitizes a single record by cleaning all its string properties.
 * This prevents errors from special characters (like null bytes or stray backslashes)
 * that can cause the database driver to fail.
 *
 * @param record The record object to clean.
 * @returns A new record object with cleaned string values.
 */
function sanitizeRecord(record: FeedbackData): FeedbackData {
  const sanitizedRecord: Record<string, unknown> = { ...record } as Record<string, unknown>;

  for (const key in sanitizedRecord) {
    if (Object.prototype.hasOwnProperty.call(sanitizedRecord, key)) {
      const value = sanitizedRecord[key];
      if (typeof value === 'string') {
        // Remove null characters and trim surrounding whitespace
        const cleaned = value.replace(/\0/g, '').trim();
        sanitizedRecord[key] = cleaned;
      }
    }
  }

  return sanitizedRecord as FeedbackData;
}

export async function replaceFeedbackRecords(tenantId: string, records: Array<Record<string, unknown>>): Promise<void> {
  console.log(`Replacing ${records.length} feedback records for tenant ID: ${tenantId}`);

  // INTEGRATION: Sanitize every record before further processing.
  const mapped = records.map(r => mapExcelRowToFeedbackData(r));
  const sanitizedData = mapped.map(sanitizeRecord);

  const recordsWithTenantId = sanitizedData.map(record => ({
    ...record,
    tenantId: tenantId,
  }));

  try {
    // Use a transaction to ensure we either delete and create, or do neither.
    await prisma.$transaction([
      // 1. Delete all existing records for this tenant
      prisma.feedbackRecord.deleteMany({
        where: { tenantId: tenantId },
      }),
      // 2. Create all the new records with the sanitized data
      prisma.feedbackRecord.createMany({
        data: recordsWithTenantId,
      }),
    ]);
    console.log(`Successfully replaced records for tenant ID: ${tenantId}`);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    console.error(`Error replacing feedback records for tenant ID ${tenantId}:`, message);
    throw new Error(`Database transaction failed for tenant ID ${tenantId}.`);
  }
}
