-- CreateEnum
CREATE TYPE "CollectionKind" AS ENUM ('LIST', 'PLAN');

-- CreateEnum
CREATE TYPE "SyncStatus" AS ENUM ('PENDING', 'SYNCED', 'FAILED');

-- AlterEnum
-- This migration adds more than one value to an enum.
-- With PostgreSQL versions 11 and earlier, this is not possible
-- in a single migration. This can be worked around by creating
-- multiple migrations, each migration adding only one value to
-- the enum.


ALTER TYPE "Checker" ADD VALUE 'ANY_ORDER';
ALTER TYPE "Checker" ADD VALUE 'ANY_ORDER_NESTED';
ALTER TYPE "Checker" ADD VALUE 'SPECIAL';

-- DropForeignKey
ALTER TABLE "StudyPlan" DROP CONSTRAINT "StudyPlan_ownerId_fkey";

-- DropForeignKey
ALTER TABLE "StudyPlanCheck" DROP CONSTRAINT "StudyPlanCheck_itemId_fkey";

-- DropForeignKey
ALTER TABLE "StudyPlanCheck" DROP CONSTRAINT "StudyPlanCheck_userId_fkey";

-- DropForeignKey
ALTER TABLE "StudyPlanItem" DROP CONSTRAINT "StudyPlanItem_planId_fkey";

-- DropForeignKey
ALTER TABLE "StudyPlanItem" DROP CONSTRAINT "StudyPlanItem_problemId_fkey";

-- AlterTable
ALTER TABLE "Problem" ADD COLUMN     "altUrl" TEXT,
ADD COLUMN     "difficultyEstimated" BOOLEAN NOT NULL DEFAULT false,
ADD COLUMN     "leetcodeSlug" TEXT,
ADD COLUMN     "specialJudge" TEXT;

-- AlterTable
ALTER TABLE "UserProblemState" ADD COLUMN     "selfReported" BOOLEAN NOT NULL DEFAULT false;

-- DropTable
DROP TABLE "StudyPlan";

-- DropTable
DROP TABLE "StudyPlanCheck";

-- DropTable
DROP TABLE "StudyPlanItem";

-- CreateTable
CREATE TABLE "Collection" (
    "id" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "description" TEXT NOT NULL,
    "kind" "CollectionKind" NOT NULL DEFAULT 'LIST',
    "attribution" TEXT,
    "sourceUrl" TEXT,
    "ownerId" TEXT,
    "visibility" "Visibility" NOT NULL DEFAULT 'PUBLIC',
    "order" INTEGER NOT NULL DEFAULT 0,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "Collection_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "CollectionProblem" (
    "collectionId" TEXT NOT NULL,
    "problemId" TEXT NOT NULL,
    "order" INTEGER NOT NULL,
    "section" TEXT,

    CONSTRAINT "CollectionProblem_pkey" PRIMARY KEY ("collectionId","problemId")
);

-- CreateTable
CREATE TABLE "Company" (
    "id" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "name" TEXT NOT NULL,

    CONSTRAINT "Company_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "ProblemCompany" (
    "problemId" TEXT NOT NULL,
    "companyId" TEXT NOT NULL,

    CONSTRAINT "ProblemCompany_pkey" PRIMARY KEY ("problemId","companyId")
);

-- CreateTable
CREATE TABLE "GithubConnection" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "githubUserId" INTEGER NOT NULL,
    "login" TEXT NOT NULL,
    "tokenEncrypted" TEXT NOT NULL,
    "scopes" TEXT NOT NULL,
    "repoOwner" TEXT,
    "repoName" TEXT,
    "repoPrivate" BOOLEAN,
    "repoBranch" TEXT,
    "autoSync" BOOLEAN NOT NULL DEFAULT true,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "GithubConnection_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "GithubSync" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "problemId" TEXT NOT NULL,
    "language" "Language" NOT NULL,
    "submissionId" TEXT NOT NULL,
    "path" TEXT NOT NULL,
    "status" "SyncStatus" NOT NULL DEFAULT 'PENDING',
    "error" TEXT,
    "commitSha" TEXT,
    "fileSha" TEXT,
    "attempts" INTEGER NOT NULL DEFAULT 0,
    "syncedAt" TIMESTAMP(3),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "GithubSync_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "Collection_slug_key" ON "Collection"("slug");

-- CreateIndex
CREATE INDEX "Collection_ownerId_idx" ON "Collection"("ownerId");

-- CreateIndex
CREATE INDEX "CollectionProblem_problemId_idx" ON "CollectionProblem"("problemId");

-- CreateIndex
CREATE INDEX "CollectionProblem_collectionId_order_idx" ON "CollectionProblem"("collectionId", "order");

-- CreateIndex
CREATE UNIQUE INDEX "Company_slug_key" ON "Company"("slug");

-- CreateIndex
CREATE INDEX "ProblemCompany_companyId_idx" ON "ProblemCompany"("companyId");

-- CreateIndex
CREATE UNIQUE INDEX "GithubConnection_userId_key" ON "GithubConnection"("userId");

-- CreateIndex
CREATE INDEX "GithubSync_userId_status_idx" ON "GithubSync"("userId", "status");

-- CreateIndex
CREATE UNIQUE INDEX "GithubSync_userId_problemId_language_key" ON "GithubSync"("userId", "problemId", "language");

-- CreateIndex
CREATE UNIQUE INDEX "Problem_leetcodeSlug_key" ON "Problem"("leetcodeSlug");

-- AddForeignKey
ALTER TABLE "Collection" ADD CONSTRAINT "Collection_ownerId_fkey" FOREIGN KEY ("ownerId") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "CollectionProblem" ADD CONSTRAINT "CollectionProblem_collectionId_fkey" FOREIGN KEY ("collectionId") REFERENCES "Collection"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "CollectionProblem" ADD CONSTRAINT "CollectionProblem_problemId_fkey" FOREIGN KEY ("problemId") REFERENCES "Problem"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "ProblemCompany" ADD CONSTRAINT "ProblemCompany_problemId_fkey" FOREIGN KEY ("problemId") REFERENCES "Problem"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "ProblemCompany" ADD CONSTRAINT "ProblemCompany_companyId_fkey" FOREIGN KEY ("companyId") REFERENCES "Company"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "GithubConnection" ADD CONSTRAINT "GithubConnection_userId_fkey" FOREIGN KEY ("userId") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "GithubSync" ADD CONSTRAINT "GithubSync_userId_fkey" FOREIGN KEY ("userId") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "GithubSync" ADD CONSTRAINT "GithubSync_problemId_fkey" FOREIGN KEY ("problemId") REFERENCES "Problem"("id") ON DELETE CASCADE ON UPDATE CASCADE;

