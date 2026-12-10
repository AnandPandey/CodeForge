import { z } from "zod";

export const topicSchema = z.object({
  slug: z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/).max(60),
  name: z.string().trim().min(1).max(80),
  description: z.string().trim().min(1).max(1000),
  order: z.number().int().min(0).max(1000).optional(),
  prerequisites: z.array(z.string().max(60)).max(10).optional(),
});
