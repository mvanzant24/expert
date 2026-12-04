// Reads the agents from .claude/agents/ and team/roster.json, plus the knowledge docs,
// and writes two files:
//   web/src/team.generated.json            public: names, roles, personalities, models (shown in the browser)
//   netlify/lib/team.server.generated.json  private: agent instructions + knowledge (server only)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const read = (p) => fs.readFileSync(path.join(root, p), "utf8");

export function parseAgent(text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
  if (!m) throw new Error("Agent file is missing frontmatter");
  const meta = {};
  for (const line of m[1].split("\n")) {
    const i = line.indexOf(":");
    if (i > 0) meta[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  return { meta, body: m[2].trim() };
}

// Knowledge every agent shares, plus each agent's own knowledge/<slug>/ folder.
const SHARED_DOCS = [
  "Docs/reselling-automation-plan.md",
  "Docs/pricing-strategy.md",
  "Docs/listing-automation.md",
  "Docs/specs/december-2026-selling-priorities.md",
  "Docs/design/website-design-direction.md",
  "Docs/team-and-roles.md",
];
const TEXT_EXT = new Set([".md", ".txt", ".csv", ".json"]);

function folderDocs(dir) {
  const abs = path.join(root, dir);
  if (!fs.existsSync(abs)) return [];
  return fs.readdirSync(abs)
    .filter((f) => TEXT_EXT.has(path.extname(f).toLowerCase()) && f.toLowerCase() !== "readme.md")
    .sort()
    .map((f) => ({ path: `${dir}/${f}`, text: fs.readFileSync(path.join(abs, f), "utf8") }));
}

export function buildTeam() {
  const roster = JSON.parse(read("team/roster.json"));
  const order = roster.groups.flatMap((g) => g.agents);
  const pub = { orchestrator: roster.orchestrator, groups: roster.groups, agents: {} };
  const priv = { orchestrator: roster.orchestrator, shared: [], agents: {} };

  for (const slug of order) {
    const file = `.claude/agents/${slug}.md`;
    const { meta, body } = parseAgent(read(file));
    const r = roster.agents[slug];
    if (!r) throw new Error(`team/roster.json has no entry for ${slug}`);
    const model = meta.model || "opus";
    pub.agents[slug] = { slug, first: r.first, role: r.role, color: r.color, voice: r.voice, style: r.style, model,
      description: meta.description || "" };
    priv.agents[slug] = { slug, first: r.first, role: r.role, model, instructions: body,
      knowledge: folderDocs(`knowledge/${slug}`) };
  }
  priv.shared = SHARED_DOCS.filter((p) => fs.existsSync(path.join(root, p))).map((p) => ({ path: p, text: read(p) }));
  return { pub, priv };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { pub, priv } = buildTeam();
  fs.writeFileSync(path.join(root, "web/src/team.generated.json"), JSON.stringify(pub, null, 2));
  fs.mkdirSync(path.join(root, "netlify/lib"), { recursive: true });
  fs.writeFileSync(path.join(root, "netlify/lib/team.server.generated.json"), JSON.stringify(priv));
  const kb = priv.shared.reduce((n, d) => n + d.text.length, 0);
  console.log(`Team built: ${Object.keys(pub.agents).length} agents, ${priv.shared.length} shared docs (${Math.round(kb / 1000)} KB).`);
}
