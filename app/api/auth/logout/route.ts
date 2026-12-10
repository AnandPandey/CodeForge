import { json, route } from "@/lib/api";
import { AUTH_PROVIDER } from "@/lib/auth/config";
import { destroySession } from "@/lib/auth/session";
import { supabaseServer } from "@/lib/auth/supabase";

export const POST = route(async () => {
  if (AUTH_PROVIDER === "supabase") {
    const supabase = await supabaseServer();
    await supabase.auth.signOut();
  } else {
    await destroySession();
  }
  return json({ ok: true });
});
