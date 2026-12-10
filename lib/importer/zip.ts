import { unzipSync } from "fflate";

/** Limits that keep a malicious archive (zip bomb, huge file count) from exhausting memory. */
export const ZIP_LIMITS = {
  maxCompressedBytes: 20 * 1024 * 1024,
  maxEntries: 1000,
  maxFileBytes: 16 * 1024 * 1024,
  maxTotalBytes: 64 * 1024 * 1024,
  maxRatio: 200,
};

export class ZipError extends Error {}

/** Rejects absolute paths, drive letters, `..` segments and other path traversal tricks. */
export function safeEntryPath(name: string): string | null {
  const n = name.replace(/\\/g, "/");
  if (n.startsWith("/") || /^[a-zA-Z]:/.test(n) || n.includes("\0")) return null;
  const parts = n.split("/").filter((p) => p !== "" && p !== ".");
  if (parts.some((p) => p === "..")) return null;
  if (parts.length === 0) return null;
  return parts.join("/");
}

/**
 * Extracts a ZIP fully in memory (nothing is written to disk). Sizes are checked
 * from the central directory before decompression, then re-checked on the
 * actual output. macOS metadata entries are skipped.
 */
export function readZip(data: Uint8Array): Map<string, Uint8Array> {
  if (data.byteLength > ZIP_LIMITS.maxCompressedBytes) throw new ZipError("ZIP file is too large");
  let entries = 0;
  let declaredTotal = 0;
  const rejected: string[] = [];
  let raw: Record<string, Uint8Array>;
  try {
    raw = unzipSync(data, {
      filter(file) {
        if (file.name.endsWith("/")) return false;
        if (file.name.startsWith("__MACOSX/") || file.name.split("/").pop()?.startsWith("._")) return false;
        entries++;
        if (entries > ZIP_LIMITS.maxEntries) throw new ZipError(`ZIP has more than ${ZIP_LIMITS.maxEntries} files`);
        if (!safeEntryPath(file.name)) {
          rejected.push(file.name);
          return false;
        }
        if (file.originalSize > ZIP_LIMITS.maxFileBytes) throw new ZipError(`${file.name} is too large when extracted`);
        if (file.size > 0 && file.originalSize / file.size > ZIP_LIMITS.maxRatio && file.originalSize > 1024 * 1024) {
          throw new ZipError(`${file.name} has a suspicious compression ratio`);
        }
        declaredTotal += file.originalSize;
        if (declaredTotal > ZIP_LIMITS.maxTotalBytes) throw new ZipError("ZIP contents are too large when extracted");
        return true;
      },
    });
  } catch (err) {
    if (err instanceof ZipError) throw err;
    throw new ZipError("Could not read the ZIP file (is it a valid, unencrypted ZIP?)");
  }
  if (rejected.length) throw new ZipError(`Unsafe path(s) in ZIP: ${rejected.slice(0, 3).join(", ")}`);
  const out = new Map<string, Uint8Array>();
  let total = 0;
  for (const [name, bytes] of Object.entries(raw)) {
    total += bytes.byteLength;
    if (bytes.byteLength > ZIP_LIMITS.maxFileBytes || total > ZIP_LIMITS.maxTotalBytes) {
      throw new ZipError("ZIP contents are too large when extracted");
    }
    out.set(safeEntryPath(name)!, bytes);
  }
  return out;
}

export const decodeText = (b: Uint8Array) => new TextDecoder("utf-8", { fatal: false }).decode(b).replace(/^﻿/, "");
