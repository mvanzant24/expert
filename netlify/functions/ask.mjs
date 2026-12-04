// POST /api/ask  { mode: "route" | "expert" | "synthesize", messages, expert?, answers? }
import Anthropic from "@anthropic-ai/sdk";
import team from "../lib/team.server.generated.json";
import * as core from "../lib/core.mjs";

export default async (req) => core.handle(req, team, () => new Anthropic());
export const config = { path: "/api/ask" };
