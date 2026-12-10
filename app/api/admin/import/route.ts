import { ApiError, json, route } from "@/lib/api";
import { requireAdmin } from "@/lib/auth";
import { datasetSchema, importDataset } from "@/lib/dataset";
import { prisma } from "@/lib/prisma";

/** Imports a JSON problem dataset (same format as content/problems.json) as curated problems. */
export const POST = route(async (req) => {
  await requireAdmin();
  const form = await req.formData().catch(() => null);
  const file = form?.get("file");
  if (!(file instanceof File)) throw new ApiError(400, "no_file", "Choose a .json dataset file");
  if (file.size > 60 * 1024 * 1024) throw new ApiError(413, "payload_too_large", "Dataset is larger than 60 MB");
  let data: unknown;
  try {
    data = JSON.parse(await file.text());
  } catch {
    throw new ApiError(400, "invalid_json", "Dataset is not valid JSON");
  }
  const parsed = datasetSchema.safeParse(data);
  if (!parsed.success) {
    const i = parsed.error.issues[0];
    throw new ApiError(400, "invalid_dataset", `Invalid dataset at ${i.path.join(".")}: ${i.message}`);
  }
  const maxOrder = await prisma.problem.aggregate({ where: { source: "CURATED" }, _max: { order: true } });
  const result = await importDataset(parsed.data, { startOrder: maxOrder._max.order ?? 0 });
  return json(result);
});
