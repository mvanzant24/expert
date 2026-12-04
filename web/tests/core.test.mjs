import test from "node:test";
import assert from "node:assert/strict";
import { buildTeam, parseAgent } from "../scripts/build-team.mjs";
import * as core from "../../netlify/lib/core.mjs";

const { pub, priv } = buildTeam();
const env = { ANTHROPIC_API_KEY: "test" };
const req = (body, headers = {}) => new Request("http://x/api/ask", { method: "POST", headers: { "content-type": "application/json", ...headers }, body: JSON.stringify(body) });

function fakeClient(text, calls = []) {
  const events = [...text].map((ch) => ({ type: "content_block_delta", delta: { type: "text_delta", text: ch } }));
  return {
    beta: { messages: {
      create: async (p) => { calls.push(p); return { content: [{ type: "text", text }] }; },
      stream: (p) => { calls.push(p); return { async *[Symbol.asyncIterator]() { yield* events; }, finalMessage: async () => ({ stop_reason: "end_turn" }) }; },
    } },
  };
}
const readStream = async (res) => (await res.text()).trim().split("\n").map((l) => JSON.parse(l));

test("every agent file parses and has a roster entry and model", () => {
  assert.equal(Object.keys(pub.agents).length, 12);
  for (const a of Object.values(pub.agents)) { assert.ok(a.first && a.role && a.model); }
  assert.throws(() => parseAgent("no frontmatter"));
});

test("public team file never contains agent instructions or knowledge", () => {
  const s = JSON.stringify(pub);
  assert.ok(!s.includes("instructions") && !s.includes("knowledge"));
});

test("password is enforced when APP_PASSWORD is set", async () => {
  const res = await core.handle(req({ mode: "route", messages: [{ role: "user", content: "hi" }] }), priv, () => fakeClient("{}"), { ...env, APP_PASSWORD: "pw" });
  assert.equal(res.status, 401);
  const ok = await core.handle(req({ mode: "route", messages: [{ role: "user", content: "hi" }] }, { "x-app-password": "pw" }), priv, () => fakeClient('{"experts":["data-analyst"],"reason":"r"}'), { ...env, APP_PASSWORD: "pw" });
  assert.equal(ok.status, 200);
});

test("missing API key gives a clear error", async () => {
  const res = await core.handle(req({ mode: "route", messages: [{ role: "user", content: "hi" }] }), priv, () => fakeClient("{}"), {});
  assert.equal(res.status, 500);
  assert.match((await res.json()).error, /ANTHROPIC_API_KEY/);
});

test("route drops unknown experts and the orchestrator, caps at 4, falls back when empty", async () => {
  const res = await core.handle(req({ mode: "route", messages: [{ role: "user", content: "q" }] }), priv,
    () => fakeClient('{"experts":["orchestrator","hacker","data-analyst","data-analyst"],"reason":"x"}'), env);
  assert.deepEqual((await res.json()).experts, ["data-analyst"]);
  assert.equal(core.pickExperts(priv, {}).length, 2);
});

test("expert mode streams text and sends cached shared knowledge with fallbacks", async () => {
  const calls = [];
  const res = await core.handle(req({ mode: "expert", expert: "ux-designer", messages: [{ role: "user", content: "q" }] }), priv, () => fakeClient("Hello", calls), env);
  const evs = await readStream(res);
  assert.equal(evs.filter((e) => e.t === "text").map((e) => e.v).join(""), "Hello");
  assert.equal(evs.at(-1).t, "done");
  const p = calls[0];
  assert.equal(p.model, "claude-sonnet-5-5");
  assert.equal(p.fallbacks, "default");
  assert.deepEqual(p.system[0].cache_control, { type: "ephemeral" });
  assert.match(p.system[0].text, /pricing-strategy\.md/);
});

test("unknown expert and bad messages are rejected", async () => {
  assert.equal((await core.handle(req({ mode: "expert", expert: "nobody", messages: [{ role: "user", content: "q" }] }), priv, () => fakeClient(""), env)).status, 400);
  assert.equal((await core.handle(req({ mode: "expert", expert: "ux-designer", messages: [{ role: "assistant", content: "q" }] }), priv, () => fakeClient(""), env)).status, 400);
});

test("cleanMessages merges same-role turns and trims history", () => {
  const out = core.cleanMessages([{ role: "assistant", content: "a" }, { role: "user", content: "x" }, { role: "user", content: "y" }]);
  assert.deepEqual(out, [{ role: "user", content: "x\n\ny" }]);
  const long = Array.from({ length: 41 }, (_, i) => ({ role: i % 2 ? "assistant" : "user", content: "m" + i }));
  assert.ok(core.cleanMessages(long).length <= 12);
});

test("synthesis includes every expert's answer", async () => {
  const calls = [];
  await (await core.handle(req({ mode: "synthesize", messages: [{ role: "user", content: "q" }], answers: [{ slug: "data-analyst", text: "Track sell-through." }] }), priv, () => fakeClient("ok", calls), env)).text();
  assert.match(calls[0].messages.at(-1).content, /Track sell-through/);
});

test("stream errors become friendly messages", async () => {
  const client = { beta: { messages: { stream: () => ({ async *[Symbol.asyncIterator]() { const e = new Error("x"); e.status = 429; throw e; }, finalMessage: async () => ({}) }) } } };
  const evs = await readStream(core.streamResponse(client, {}));
  assert.equal(evs.at(-1).t, "error");
  assert.match(evs.at(-1).v, /Too many requests/);
});
