// Ask Margot (the reseller-domain-expert agent) a question from the command line.
//   node ask-margot.mjs "Is a $12 wool coat worth listing on Poshmark?"
//   npm run check    (loads Margot without calling the API)
// To use a different expert, change AGENT below (any file name in .claude/agents/).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { query } from "@anthropic-ai/claude-agent-sdk";

const AGENT = "reseller-domain-expert";
const MODELS = { opus: "claude-opus-5-5", sonnet: "claude-sonnet-5-5", haiku: "claude-haiku-5-5" };
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

export function loadAgent(slug = AGENT) {
  const text = fs.readFileSync(path.join(root, ".claude/agents", `${slug}.md`), "utf8");
  const m = text.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
  if (!m) throw new Error(`${slug}.md has no frontmatter`);
  const meta = Object.fromEntries(m[1].split("\n").filter((l) => l.includes(":"))
    .map((l) => [l.slice(0, l.indexOf(":")).trim(), l.slice(l.indexOf(":") + 1).trim()]));
  const dir = path.join(root, "knowledge", slug);
  const knowledge = fs.existsSync(dir)
    ? fs.readdirSync(dir).filter((f) => /\.(md|txt|csv|json)$/i.test(f) && f.toLowerCase() !== "readme.md").sort()
        .map((f) => ({ path: `knowledge/${slug}/${f}`, text: fs.readFileSync(path.join(dir, f), "utf8") }))
    : [];
  const name = (body) => (body.match(/Your name is (\w+)/) || [])[1] || slug;
  return { slug, meta, name: name(m[2]), model: MODELS[meta.model] || MODELS.opus, instructions: m[2].trim(), knowledge };
}

function systemPrompt(a) {
  const docs = a.knowledge.map((d) => `<doc path="${d.path}">\n${d.text}\n</doc>`).join("\n\n");
  return `${a.instructions}\n\n${docs ? `Your knowledge folder:\n${docs}\n\n` : ""}` +
    "You are answering from the command line. Use Read, Grep and Glob to check Docs/ and knowledge/ when useful. " +
    "End with a short 'Sources:' line listing the files you used. Be concise. Say when you are unsure.";
}

const args = process.argv.slice(2);
if (args[0] === "--check") {
  const a = loadAgent();
  console.log(`Loaded ${a.name} (${a.slug}) on ${a.model}: ${a.instructions.length} chars of instructions, ` +
    `${a.knowledge.length} knowledge file(s): ${a.knowledge.map((d) => d.path).join(", ") || "none yet"}.`);
  console.log("OK — no API call made.");
} else if (args.length) {
  if (!process.env.ANTHROPIC_API_KEY) { console.error("Set ANTHROPIC_API_KEY first (see README.md)."); process.exit(1); }
  const a = loadAgent();
  console.error(`Asking ${a.name}…\n`);
  for await (const msg of query({
    prompt: args.join(" "),
    options: {
      cwd: root, model: a.model, systemPrompt: systemPrompt(a), settingSources: [],
      allowedTools: ["Read", "Grep", "Glob"], disallowedTools: ["Bash", "Write", "Edit", "WebFetch", "WebSearch"],
      maxTurns: 8,
    },
  })) {
    if (msg.type === "result") {
      if (msg.subtype === "success") console.log(msg.result);
      else { console.error(`Stopped: ${msg.subtype}`); process.exit(1); }
    }
  }
} else {
  console.log('Usage: node ask-margot.mjs "your question"   |   npm run check');
}
