import { createHash, randomBytes } from "node:crypto";

/** A random URL-safe token. Only its SHA-256 hash is ever stored. */
export function newToken() {
  const token = randomBytes(32).toString("base64url");
  return { token, hash: sha256(token) };
}

export const sha256 = (value: string) => createHash("sha256").update(value).digest("hex");
