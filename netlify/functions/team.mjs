// GET /api/config  tells the browser whether a password is needed (never reveals it).
export default async () => new Response(JSON.stringify({ passwordRequired: Boolean(process.env.APP_PASSWORD) }),
  { headers: { "content-type": "application/json", "cache-control": "no-store" } });
export const config = { path: "/api/config" };
