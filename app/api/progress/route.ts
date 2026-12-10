import { json, route } from "@/lib/api";
import { requireUser } from "@/lib/auth";
import { getProgress } from "@/lib/progress";

export const GET = route(async () => json(await getProgress(await requireUser())));
