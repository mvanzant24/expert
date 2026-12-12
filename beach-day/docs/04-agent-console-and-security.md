# 4. Agent Console: chat, propose, approve, commit, redeploy

## What it does
1. **Lists every agent** in `.claude/agents/*.md`, showing name, role, **model**, and **personality** (first name, voice, working style from the agent's `## Persona` section).
   - A build-time script (or a function) produces a **public** `agents.json` that contains only these display fields. It must never include the agent's instructions.
2. **Lets you chat with any agent.** The browser sends messages to `/api/chat`. The function loads that agent's file server-side, calls Claude, and streams the reply back.
3. **Lets an agent propose a code change.** The agent returns a structured **proposal**: summary, risk notes, and a list of `{path, new_content}`. The proposal is stored in Netlify Blobs with status `pending`.
4. **Shows the proposal as a diff** in the Console, with **Approve** and **Reject** buttons.
5. **Commits only on Approve.** The function re-checks everything, commits to GitHub through the REST API, and Netlify redeploys on the push.

```
Browser ──/api/chat (stream)──▶ chat.mjs ──▶ Claude
Browser ──/api/propose──▶ propose.mjs ──▶ job-background.mjs (≤15 min) ──▶ Claude ──▶ Blobs: proposal{pending}
Browser ──/api/job-status?id──▶ reads Blobs (poll every 2–3 s)
Browser ──/api/approve {id, csrf}──▶ approve.mjs ──▶ re-validate ──▶ GitHub PUT contents ──▶ push ──▶ Netlify redeploy
```

## Committing to GitHub (REST API)
- **Endpoint:** `PUT /repos/{owner}/{repo}/contents/{path}`, with body `{ message, content: <base64>, branch, sha? }`. Updating an existing file requires its current blob `sha`; get it first with `GET /repos/{owner}/{repo}/contents/{path}?ref=main`.
  - If someone changed the file since the proposal was made, the sha no longer matches and GitHub rejects the update. Show **"File changed since proposal — regenerate."**
- **One file per commit with this endpoint.** For a multi-file change in **one** commit, use the Git Data API instead (create blobs → tree → commit → update the ref). **(verify endpoints in the GitHub REST docs)** v1 can accept one commit per file.
- **Fine-grained personal access token:** for "Create or update file contents", GitHub requires **Contents: write** (plus **Workflows: write** only if a file under `.github/workflows/` is touched). Set up the token like this:
  - **Repository access:** *Only select repositories*, and pick **this one repo**.
  - **Permissions:** Contents **read and write**. Metadata read is added automatically. **Nothing else**, which deliberately excludes Workflows, so an agent can't change CI.
  - **Expiration:** 90 days or less; put a reminder in the calendar to rotate it.
  - Store it as `GITHUB_TOKEN`, scoped to Functions.
- **Commit message:** `"<agent first name>: <summary>"` followed by `Approved-by: console`, so changes are traceable.

## Security checklist
| Risk | Control |
|---|---|
| Strangers spend your Claude credits or push code | **Password gate:** `/api/login` compares the password against `CONSOLE_PASSWORD_HASH` (scrypt or bcrypt, constant-time compare). It returns an **HttpOnly, Secure, SameSite=Strict** session cookie signed with `SESSION_SECRET` and lasting about 12 hours. Every `/api/*` request checks the cookie. **Lockout:** after 5 failures per IP, block for 15 minutes (counter kept in Blobs). |
| Secrets leak to the browser | Keys exist only in function environment variables. `agents.json` holds display fields only. Responses never echo the environment. Strip any token-looking strings from errors. |
| Agent writes outside its lane | **Path allow-list** enforced **in `approve.mjs`**, not in the prompt. Allow `site/**` (except `site/console/**`), `tests/**` and `docs/**`. **Deny** `netlify/**`, `netlify.toml`, `package*.json`, `.github/**`, `.claude/**`, and dotfiles. Normalize paths and reject `..`, absolute paths and symlinks. Cap file count (e.g. ≤10) and size (e.g. ≤200 KB each). |
| Prompt injection (a fetched page or user text tells the agent to "commit this") | The agent can only **propose**. Approve is a human click, and the server re-validates the stored proposal: same id, still `pending`, allow-list passes. The browser can't change proposal content between review and approve, because the server commits what is stored, not what the client sends. |
| Cross-site request forgery on Approve | SameSite=Strict cookie, plus a CSRF token in the request body, plus an `Origin` check. |
| Abuse and cost spikes | Netlify `rateLimit` on each function (e.g. chat 20/min per IP, approve 10/min). Set a per-day spend cap in the Claude Console. Use `max_tokens` limits and the cheaper model for chat where quality allows. |
| Bad change breaks the live site | Netlify **Deploy Previews** or a branch deploy for risky changes. One-click **rollback** in Netlify Deploys. `npm test` runs in the build. Optional v2: commit to a `console/*` branch and open a PR instead of pushing to `main`. |
| Changing CI or the deploy itself | The token has no Workflows permission, and the allow-list denies `netlify.toml`, `package.json` and `.github/`. |

## Long agent jobs vs Netlify time limits
- **Chat** fits in a streaming function (60 s; keep `max_tokens` moderate and stream so the first token arrives fast).
- **Proposals** can take minutes, so run them in a **background function** (15 min). It returns 202 immediately, writes progress and the result to Blobs, and the Console polls `/api/job-status`. The background request payload is limited to 256 KB, so pass only the job id and read inputs from Blobs.
- If a job will exceed 15 minutes, split it into steps (plan → one file at a time), each a separate background run that chains through Blobs. Or move it to **Claude Managed Agents** (Anthropic runs the agent and its sandbox; beta, billed for runtime) and keep only Approve and commit on Netlify.
- **Idempotency:** every job and proposal has an id. Approving twice must not commit twice: mark the proposal `committing` with a compare-and-set, then `committed` with the commit SHA.

## Sources
- GitHub REST, repository contents (create or update): https://docs.github.com/rest/repos/contents
- GitHub, permissions required for fine-grained personal access tokens: https://docs.github.com/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens
- Netlify limits, background functions, rate limiting, Blobs: see doc 3
- Claude API (streaming, structured outputs, refusals): https://platform.claude.com/docs
