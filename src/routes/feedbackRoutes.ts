/**
 * FEEDBACK RECORDS API ROUTES
 *
 * This module defines REST API endpoints for accessing feedback analytics data.
 *
 * ENDPOINTS:
 * - GET /api/feedback - Retrieves all feedback records with full error classification data
 *
 * DATA TRANSFORMATION:
 * - Converts database records to frontend-compatible format
 * - Includes both End User and LE User error fields
 * - Provides tenant information for client segmentation
 * - Handles null values with appropriate defaults
 *
 * ERROR CLASSIFICATION STRUCTURE:
 * LE User Error Fields (Type 2):
 * - Issue Identification Error: Errors in detecting issues
 * - Issue Location Error: Errors in pinpointing issue location
 * - Issue Summary Error: Errors in summarizing identified issues
 * - Redlining Error: Errors in markup/redlining accuracy
 *
 * End User Error Fields (Type 1):
 * - False Positive: Incorrectly flagged non-issues as issues
 * - False Negative: Missed actual issues
 * - Incorrect Summary: Wrong issue descriptions
 * - Poor Summary: Low-quality issue descriptions
 * - Wrong Reference: Incorrect document references
 * - Poor Reference: Low-quality document references
 * - Unnecessary Redlines: Excessive markup
 * - Incorrect Redlining: Wrong markup placement
 *
 * @author Technical Architecture Team
 * @version 1.0.0
 * @since 2024
 */

import { Router, Request, Response } from 'express';
import { prisma } from '../lib/prisma';

const router: ReturnType<typeof Router> = Router();

/**
 * GET /api/feedback
 *
 * Retrieves all feedback records from the database with complete error classification data.
 *
 * RESPONSE FORMAT:
 * - Returns array of feedback records
 * - Each record includes client information, feedback details, and error classifications
 * - Frontend-compatible field names (space-separated keys)
 * - Null values replaced with empty strings for consistent frontend handling
 *
 * PERFORMANCE CONSIDERATIONS:
 * - Includes tenant relation for client filtering
 * - Ordered by ID for consistent pagination support
 * - Memory-efficient for current dataset size (~2,176 records)
 *
 * @returns {Array<FeedbackRecord>} Complete list of feedback records with error data
 */
router.get('/', async (req: Request, res: Response) => {
  try {
    console.log('📥 API Request: Fetching all feedback records with error classifications');

    // Fetch all feedback records with tenant information
    // Include tenant relation for client name resolution
    const records = await prisma.feedbackRecord.findMany({
      orderBy: { id: 'asc' }, // Consistent ordering for frontend processing
      include: { tenant: true }, // Include tenant data for client segmentation
    });

    // Transform database records to frontend-compatible format
    // Convert snake_case database fields to human-readable field names
    const transformedRecords = records.map((record) => ({
      // CORE FEEDBACK METADATA
      'Client': record.tenant?.name ?? '',                    // Tenant name (DXC, IBMGN)
      'CDR ID': record.cdrId ?? '',                          // Contract Document Review ID
      'Doc Name': record.docName ?? '',                      // Document filename
      'User': record.user ?? '',                             // User who provided feedback
      'Date/Time': record.dateTime ?? '',                    // Feedback timestamp
      'Type': record.type ?? '',                             // Feedback category
      'Issue Name': record.issueName ?? '',                  // Identified issue name
      'Core/Conditional': record.coreConditional ?? '',      // Issue classification
      'Issue/Non-Issue': record.issueOrNonIssue ?? '',       // Issue validation status
      'Feedback Sentiment': record.feedbackSentiment ?? '',  // Thumbs up/down sentiment
      'Prompt': record.prompt ?? '',                         // AI prompt used

      // LE USER ERROR FIELDS (Type 2 Feedback)
      // These fields track errors made by Legal Engineers during review
      'Issue Identification Error': record.issueIdentificationError ?? '',  // Failed to detect issues
      'Issue Location Error': record.issueLocationError ?? '',              // Wrong issue location
      'Issue Summary Error': record.issueSummaryError ?? '',                // Poor issue description
      'Redlining Error': record.redliningError ?? '',                       // Markup errors

      // END USER ERROR FIELDS (Type 1 Feedback)
      // These fields track system performance from end-user perspective
      'False Positive': record.falsePositive ?? '',                         // System flagged non-issues
      'False Negative': record.falseNegative ?? '',                         // System missed real issues
      'Incorrect Summary': record.incorrectSummary ?? '',                   // Wrong issue summaries
      'Poor Summary': record.poorSummary ?? '',                             // Low-quality summaries
      'Wrong Reference': record.wrongReference ?? '',                       // Incorrect document refs
      'Poor Reference': record.poorReference ?? '',                         // Low-quality document refs
      'Unnecessary Redlines': record.unnecessaryRedlines ?? '',             // Excessive markup
      'Incorrect Redlining': record.incorrectRedlining ?? '',               // Wrong markup placement

      // ADDITIONAL METADATA
      'Comment': record.comment ?? '',                       // Free-text feedback comments
      'Golden Set Summary': record.goldenSetSummary ?? '',   // Reference summary for comparison
      'Golden Set References': record.goldenSetReferences ?? '', // Reference citations
      'Feedback Type': record.feedbackType ?? 1,             // 1=End User, 2=LE User
    }));

    console.log(`✅ Successfully retrieved ${transformedRecords.length} feedback records`);
    console.log(`📊 Records breakdown: ${transformedRecords.filter(r => r['Feedback Type'] === 1).length} End User, ${transformedRecords.filter(r => r['Feedback Type'] === 2).length} LE User`);

    res.json(transformedRecords);
  } catch (error) {
    console.error('❌ API Error fetching feedback records:', error);
    res.status(500).json({
      error: 'Failed to fetch feedback records',
      message: 'Internal server error occurred while retrieving feedback data'
    });
  }
});

export default router;
