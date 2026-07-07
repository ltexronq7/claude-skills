import { getStore, getDeployStore } from "@netlify/blobs";

function limiterStore() {
  if (Netlify.context?.deploy?.context === "production") {
    return getStore("jesusbuddy-ratelimit");
  }
  return getDeployStore("jesusbuddy-ratelimit");
}

export function clientId(req: Request, context: { ip?: string }): string {
  return context.ip || req.headers.get("x-nf-client-connection-ip") || "unknown";
}

/**
 * Fixed-window per-key rate limit backed by Netlify Blobs.
 * Best-effort: if the blob store is unavailable, requests are allowed through
 * rather than failing the whole request on a limiter outage.
 */
export async function rateLimit(
  key: string,
  { windowSeconds, max }: { windowSeconds: number; max: number }
): Promise<boolean> {
  try {
    const store = limiterStore();
    const bucket = Math.floor(Date.now() / 1000 / windowSeconds);
    const blobKey = `${key}:${bucket}`;
    const current = (await store.get(blobKey, { type: "json" })) as { count: number } | null;
    const count = (current?.count || 0) + 1;
    await store.setJSON(blobKey, { count }, { metadata: { expiresAt: (bucket + 1) * windowSeconds } });
    return count <= max;
  } catch {
    return true;
  }
}
