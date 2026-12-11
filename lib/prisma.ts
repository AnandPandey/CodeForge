import { Pool } from "pg";
import { PrismaPg } from "@prisma/adapter-pg";
import { attachDatabasePool } from "@vercel/functions";
import { PrismaClient } from "@/app/generated/prisma/client";

const globalForPrisma = globalThis as unknown as { prisma?: PrismaClient };

function createPrismaClient() {
  const connectionString = process.env.DATABASE_URL;
  if (!connectionString) {
    throw new Error("DATABASE_URL is not set. Add it to .env (see README).");
  }
  const onVercel = Boolean(process.env.VERCEL);
  // Serverless platforms freeze idle functions, and the database side silently drops connections that
  // sit idle. A frozen function that wakes up and reuses such a connection waits (for minutes) on a
  // dead socket, which showed up as requests hanging. So on Vercel:
  //  - idle connections are closed after 5 s instead of lingering,
  //  - attachDatabasePool lets Vercel close idle connections before it freezes the function,
  //  - query_timeout makes a stuck query fail fast instead of hanging.
  // Locally, connections are kept for a minute because opening one is the slow part.
  const pool = new Pool({
    connectionString,
    max: 5,
    idleTimeoutMillis: onVercel ? 5_000 : 60_000,
    connectionTimeoutMillis: 10_000,
    query_timeout: 20_000,
    keepAlive: true,
  });
  if (onVercel) attachDatabasePool(pool);
  return new PrismaClient({
    adapter: new PrismaPg(pool),
    log: process.env.NODE_ENV === "development" ? ["warn", "error"] : ["error"],
  });
}

// Reuse a single client (and its pg pool) across hot reloads in development.
export const prisma = globalForPrisma.prisma ?? createPrismaClient();

if (process.env.NODE_ENV !== "production") {
  globalForPrisma.prisma = prisma;
}
