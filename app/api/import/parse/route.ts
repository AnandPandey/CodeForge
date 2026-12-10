import { z } from "zod";
import { ApiError, json, route } from "@/lib/api";
import { requireUser } from "@/lib/auth";
import { rateLimit } from "@/lib/rate-limit";
import { MAX_UPLOAD_BYTES, parseHtmlFile, parseZipPackage, type ImportDraft } from "@/lib/importer/package";
import { ZipError } from "@/lib/importer/zip";
import { sanitizeImportedHtml } from "@/lib/importer/sanitize";

const rulesSchema = z
  .object({
    title: z.string().max(200),
    statement: z.string().max(200),
    inputFormat: z.string().max(200),
    outputFormat: z.string().max(200),
    constraints: z.string().max(200),
    sampleInput: z.string().max(200),
    sampleOutput: z.string().max(200),
  })
  .partial();

/**
 * Parses uploaded .html/.htm/.zip files into editable problem drafts. Nothing is
 * saved here: the user reviews and corrects each draft, then saves it through
 * POST /api/problems. Uploaded HTML is parsed as text and never executed.
 */
export const POST = route(async (req) => {
  const user = await requireUser();
  rateLimit(`import:${user.id}`, 30, 60_000);
  const declared = Number(req.headers.get("content-length") ?? 0);
  if (declared > MAX_UPLOAD_BYTES) throw new ApiError(413, "payload_too_large", "Upload is larger than 20 MB");
  let form: FormData;
  try {
    form = await req.formData();
  } catch {
    throw new ApiError(400, "invalid_upload", "Expected a multipart form upload");
  }
  let rules = {};
  const rawRules = form.get("rules");
  if (typeof rawRules === "string" && rawRules.trim()) {
    try {
      rules = rulesSchema.parse(JSON.parse(rawRules));
    } catch {
      throw new ApiError(400, "invalid_rules", "Extraction rules must be a JSON object of CSS selectors");
    }
  }
  const files = form.getAll("files").filter((f): f is File => f instanceof File);
  if (!files.length) throw new ApiError(400, "no_files", "Choose at least one .html, .htm or .zip file");
  if (files.length > 30) throw new ApiError(400, "too_many_files", "Upload at most 30 files at once");
  const total = files.reduce((n, f) => n + f.size, 0);
  if (total > MAX_UPLOAD_BYTES) throw new ApiError(413, "payload_too_large", "Upload is larger than 20 MB");

  const drafts: ImportDraft[] = [];
  const errors: { fileName: string; message: string }[] = [];
  for (const file of files) {
    const name = file.name.slice(0, 200);
    try {
      if (/\.html?$/i.test(name)) {
        const text = new TextDecoder("utf-8", { fatal: false }).decode(await file.arrayBuffer());
        if (/\u0000/.test(text.slice(0, 2000))) throw new Error("File does not look like HTML text");
        drafts.push(parseHtmlFile(name, text, rules));
      } else if (/\.zip$/i.test(name)) {
        drafts.push(...parseZipPackage(name, new Uint8Array(await file.arrayBuffer()), rules));
      } else {
        throw new Error("Only .html, .htm and .zip files are supported");
      }
    } catch (err) {
      errors.push({ fileName: name, message: err instanceof ZipError || err instanceof Error ? err.message : "Could not read file" });
    }
  }
  // previewHtml is sanitized for the review screen; originalHtml is stored privately on save.
  return json({ drafts: drafts.map((d) => ({ ...d, previewHtml: sanitizeImportedHtml(d.originalHtml) })), errors });
});
