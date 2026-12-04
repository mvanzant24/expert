// Talks to the Netlify function at /api/ask. Streams newline-delimited JSON events.
export const MODEL_LABEL = { opus: "Opus 5.5", sonnet: "Sonnet 5.5", haiku: "Haiku 5.5" };

let password = sessionStorage.getItem("sa-password") || "";
export const setPassword = (p) => { password = p; sessionStorage.setItem("sa-password", p); };

async function post(body, signal) {
  const res = await fetch("/api/ask", {
    method: "POST", signal,
    headers: { "content-type": "application/json", "x-app-password": password },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    let msg = `Request failed (${res.status}).`;
    try { msg = (await res.json()).error || msg; } catch { /* keep default */ }
    const err = new Error(msg); err.status = res.status; throw err;
  }
  return res;
}

export async function getConfig() {
  try { const r = await fetch("/api/config"); if (r.ok) return await r.json(); } catch { /* offline/dev */ }
  return { passwordRequired: false };
}

export async function route(messages, signal) {
  return (await post({ mode: "route", messages }, signal)).json();
}

// Calls onText(fullTextSoFar) as text arrives. Resolves with the final text.
export async function stream(body, onText, signal) {
  const res = await post(body, signal);
  const reader = res.body.getReader();
  const dec = new TextDecoder();
  let buf = "", text = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    let i;
    while ((i = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
      if (!line) continue;
      const ev = JSON.parse(line);
      if (ev.t === "text") { text += ev.v; onText(text); }
      if (ev.t === "error") throw new Error(ev.v);
    }
  }
  return text;
}
