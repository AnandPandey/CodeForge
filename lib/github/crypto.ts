import { createCipheriv, createDecipheriv, randomBytes } from "node:crypto";

/**
 * AES-256-GCM encryption for GitHub access tokens stored in the database.
 * Format: v1.<iv>.<tag>.<ciphertext> (all base64url). The key comes from
 * GITHUB_TOKEN_ENCRYPTION_KEY (32 bytes, base64 or hex) and is never stored.
 */
export class EncryptionConfigError extends Error {}

function key(): Buffer {
  const raw = process.env.GITHUB_TOKEN_ENCRYPTION_KEY ?? "";
  if (!raw) throw new EncryptionConfigError("GITHUB_TOKEN_ENCRYPTION_KEY is not set");
  const buf = /^[0-9a-f]{64}$/i.test(raw) ? Buffer.from(raw, "hex") : Buffer.from(raw, "base64");
  if (buf.length !== 32) throw new EncryptionConfigError("GITHUB_TOKEN_ENCRYPTION_KEY must be 32 bytes (base64 or 64 hex characters)");
  return buf;
}

export function encryptToken(plain: string): string {
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", key(), iv);
  const enc = Buffer.concat([cipher.update(plain, "utf8"), cipher.final()]);
  return ["v1", iv.toString("base64url"), cipher.getAuthTag().toString("base64url"), enc.toString("base64url")].join(".");
}

export function decryptToken(stored: string): string {
  const [v, iv, tag, data] = stored.split(".");
  if (v !== "v1" || !iv || !tag || !data) throw new Error("Unrecognized token format");
  const decipher = createDecipheriv("aes-256-gcm", key(), Buffer.from(iv, "base64url"));
  decipher.setAuthTag(Buffer.from(tag, "base64url"));
  return Buffer.concat([decipher.update(Buffer.from(data, "base64url")), decipher.final()]).toString("utf8");
}

export const githubConfigured = () => Boolean(process.env.GITHUB_CLIENT_ID && process.env.GITHUB_CLIENT_SECRET && process.env.GITHUB_TOKEN_ENCRYPTION_KEY);
