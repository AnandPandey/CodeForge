import { json, route } from "@/lib/api";
import { getCurrentUser } from "@/lib/auth";
import { listPlans } from "@/lib/plans";

export const GET = route(async () => json({ plans: await listPlans(await getCurrentUser()) }));
