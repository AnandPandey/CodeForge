import { json, route } from "@/lib/api";
import { getCurrentUser } from "@/lib/auth";
import { listCollections } from "@/lib/collections";

export const GET = route(async () => json({ collections: await listCollections(await getCurrentUser()) }));
