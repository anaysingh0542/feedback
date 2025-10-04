-- CreateTable
CREATE TABLE "public"."Tenant" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "apiBaseUrl" TEXT NOT NULL,
    "clientId" TEXT NOT NULL,
    "clientSecret" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "Tenant_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "public"."FeedbackRecord" (
    "id" SERIAL NOT NULL,
    "tenantId" TEXT NOT NULL,
    "cdrId" TEXT,
    "docName" TEXT,
    "user" TEXT,
    "dateTime" TEXT,
    "type" TEXT,
    "issueName" TEXT,
    "coreConditional" TEXT,
    "issueOrNonIssue" TEXT,
    "feedbackSentiment" TEXT,
    "prompt" TEXT,
    "issueIdentificationError" TEXT,
    "issueLocationError" TEXT,
    "issueSummaryError" TEXT,
    "redliningError" TEXT,
    "comment" TEXT,
    "goldenSetSummary" TEXT,
    "goldenSetReferences" TEXT,

    CONSTRAINT "FeedbackRecord_pkey" PRIMARY KEY ("id")
);

-- AddForeignKey
ALTER TABLE "public"."FeedbackRecord" ADD CONSTRAINT "FeedbackRecord_tenantId_fkey" FOREIGN KEY ("tenantId") REFERENCES "public"."Tenant"("id") ON DELETE RESTRICT ON UPDATE CASCADE;
