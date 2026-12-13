// Server-side logic for the expert chat. The API key never leaves the server.
import crypto from "node:crypto";

export const MODELS = { opus: "claude-opus-5-5", sonnet: "claude-sonnet-5-5", haiku: "claude-haiku-5-5" };
const BETAS = ["server-side-fallback-2026-07-01"];
const MAX_TURNS = 12;
const MAX_CHARS = 8000;

export function modelId(alias) {
  return MODELS[alias] || (String(alias || "").startsWith("claude-") ? alias : MODELS.opus);
}

export function checkPassword(req, env = process.env) {
  const want = env.APP_PASSWORD;
  if (!want) return true;
  const got = req.headers.get("x-app-password") || "";
  const a = crypto.createHash("sha256").update(got).digest();
  const b = crypto.createHash("sha256").update(want).digest();
  return crypto.timingSafeEqual(a, b);
}

// Keep the chat history short and well-formed: alternating roles, starting with the user.
export function cleanMessages(raw) {
  if (!Array.isArray(raw)) throw new Error("messages must be a list");
  const out = [];
  for (const m of raw.slice(-MAX_TURNS)) {
    const role = m?.role === "assistant" ? "assistant" : "user";
    const content = String(m?.content ?? "").slice(0, MAX_CHARS).trim();
    if (!content) continue;
    if (out.length && out[out.length - 1].role === role) out[out.length - 1].content += "\n\n" + content;
    else out.push({ role, content });
  }
  while (out.length && out[0].role !== "user") out.shift();
  if (!out.length || out[out.length - 1].role !== "user") throw new Error("The last message must be a question.");
  return out;
}

function sharedBlock(team) {
  const docs = team.shared.map((d) => `<doc path="${d.path}">\n${d.text}\n</doc>`).join("\n\n");
  return `You are part of "Second Atelier", an AI expert team for a one-person resale business (Poshmark first; also eBay, Mercari, Depop, Vinted, Facebook Marketplace). You are an AI agent, not a real person: never claim to be human.\n\nShared business knowledge:\n${docs}`;
}

export function expertSystem(team, slug) {
  const a = team.agents[slug];
  if (!a) throw new Error(`Unknown expert: ${slug}`);
  const own = a.knowledge.length
    ? `\n\nYour own knowledge folder (knowledge/${slug}/):\n` + a.knowledge.map((d) => `<doc path="${d.path}">\n${d.text}\n</doc>`).join("\n\n")
    : `\n\nYour own knowledge folder (knowledge/${slug}/) is empty for now. Don't say you couldn't open it; if it matters, suggest documents the owner could add there.`;
  return [
    // Shared docs first, cached, so every expert reuses the same cached prefix.
    { type: "text", text: sharedBlock(team), cache_control: { type: "ephemeral" } },
    { type: "text", text: `${a.instructions}${own}\n\nYou are chatting in a web app. Answer the owner directly in well-organized Markdown. Be concise and concrete. If you are unsure, say so instead of guessing. You cannot run tools, run tests, open files or reach any live data here; say what you would do. Never say a test ran, a file was opened, a feed returned data or a number was checked: you can only see the documents above. Label every price, fee or figure as from the shared docs (cite the path) or an estimate.` },
  ];
}

export function rosterText(team) {
  return Object.values(team.agents)
    .filter((a) => a.slug !== team.orchestrator)
    .map((a) => `- ${a.slug}: ${a.first}, ${a.role}`).join("\n");
}

export function routeRequest(team, messages) {
  const slugs = Object.keys(team.agents).filter((s) => s !== team.orchestrator);
  const orch = team.agents[team.orchestrator];
  return {
    model: modelId(orch.model),
    max_tokens: 2000,
    system: [
      { type: "text", text: sharedBlock(team), cache_control: { type: "ephemeral" } },
      { type: "text", text: `${orch.instructions}\n\nRight now your only job is routing. Pick the 2 to 4 specialists best suited to the owner's latest question. Specialists:\n${rosterText(team)}` },
    ],
    messages,
    thinking: { type: "adaptive" },
    output_config: {
      effort: "low",
      format: { type: "json_schema", schema: {
        type: "object", additionalProperties: false, required: ["experts", "reason"],
        properties: {
          experts: { type: "array", items: { type: "string", enum: slugs } },
          reason: { type: "string" },
        },
      } },
    },
  };
}

export function pickExperts(team, parsed) {
  const valid = new Set(Object.keys(team.agents).filter((s) => s !== team.orchestrator));
  const picked = [...new Set((parsed?.experts || []).filter((s) => valid.has(s)))].slice(0, 4);
  return picked.length ? picked : ["reseller-domain-expert", "product-manager"].filter((s) => valid.has(s));
}

export function expertRequest(team, slug, messages) {
  return {
    model: modelId(team.agents[slug].model),
    max_tokens: 6000,
    system: expertSystem(team, slug),
    messages,
    thinking: { type: "adaptive" },
    output_config: { effort: "medium" },
  };
}

export function synthesisRequest(team, messages, answers) {
  const orch = team.orchestrator;
  const notes = answers.map((x) => {
    const a = team.agents[x.slug];
    return `<expert slug="${x.slug}" name="${a ? a.first : x.slug}" role="${a ? a.role : ""}">\n${String(x.text || "").slice(0, 12000)}\n</expert>`;
  }).join("\n\n");
  const last = messages[messages.length - 1];
  const withNotes = [...messages.slice(0, -1), { role: "user", content:
    `${last.content}\n\n---\nYour specialists answered below. Combine them into one answer for the owner: recommendation first, then key reasons, risks, next steps and open questions. Name who said what when they disagree, and settle it.\n\n${notes}` }];
  return expertRequest(team, orch, withNotes);
}

// Stream text deltas to the browser as newline-delimited JSON events.
export function streamResponse(client, params) {
  const enc = new TextEncoder();
  const send = (ctrl, obj) => ctrl.enqueue(enc.encode(JSON.stringify(obj) + "\n"));
  return new Response(new ReadableStream({
    async start(ctrl) {
      try {
        const stream = client.beta.messages.stream({ ...params, betas: BETAS, fallbacks: "default" });
        for await (const ev of stream) {
          if (ev.type === "content_block_delta" && ev.delta?.type === "text_delta") send(ctrl, { t: "text", v: ev.delta.text });
        }
        const final = await stream.finalMessage();
        if (final.stop_reason === "refusal") send(ctrl, { t: "error", v: "The model declined to answer this one. Try rephrasing." });
        if (final.stop_reason === "max_tokens") send(ctrl, { t: "text", v: "\n\n_(Answer cut short.)_" });
        send(ctrl, { t: "done" });
      } catch (err) {
        send(ctrl, { t: "error", v: friendlyError(err) });
      }
      ctrl.close();
    },
  }), { headers: { "content-type": "application/x-ndjson; charset=utf-8", "cache-control": "no-store" } });
}

export function friendlyError(err) {
  const s = err?.status;
  if (s === 401) return "The server's Anthropic API key is missing or wrong. Check ANTHROPIC_API_KEY in Netlify.";
  if (s === 429) return "Too many requests right now. Wait a minute and try again.";
  if (s === 529 || s >= 500) return "Claude is busy right now. Try again in a moment.";
  if (s === 400) return "The request was rejected: " + (err?.error?.error?.message || err?.message || "bad request");
  return "Something went wrong: " + (err?.message || String(err));
}

export function json(body, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });
}

export async function handle(req, team, makeClient, env = process.env) {
  if (req.method !== "POST") return json({ error: "Use POST." }, 405);
  if (!checkPassword(req, env)) return json({ error: "Wrong or missing team password." }, 401);
  if (!env.ANTHROPIC_API_KEY) return json({ error: "ANTHROPIC_API_KEY is not set in Netlify environment variables." }, 500);
  let body;
  try { body = await req.json(); } catch { return json({ error: "Send JSON." }, 400); }
  let messages;
  try { messages = cleanMessages(body.messages); } catch (e) { return json({ error: e.message }, 400); }
  const client = makeClient();
  try {
    if (body.mode === "route") {
      const msg = await client.beta.messages.create({ ...routeRequest(team, messages), betas: BETAS, fallbacks: "default" });
      const text = msg.content.filter((b) => b.type === "text").map((b) => b.text).join("");
      let parsed = {};
      try { parsed = JSON.parse(text); } catch { /* fall back to defaults */ }
      return json({ experts: pickExperts(team, parsed), reason: parsed.reason || "" });
    }
    if (body.mode === "expert") {
      if (!team.agents[body.expert]) return json({ error: "Unknown expert." }, 400);
      return streamResponse(client, expertRequest(team, body.expert, messages));
    }
    if (body.mode === "synthesize") {
      const answers = Array.isArray(body.answers) ? body.answers.slice(0, 4) : [];
      return streamResponse(client, synthesisRequest(team, messages, answers));
    }
    return json({ error: "Unknown mode." }, 400);
  } catch (err) {
    return json({ error: friendlyError(err) }, err?.status === 401 ? 502 : 500);
  }
}

export const _BETAS = BETAS;
