import { useEffect, useMemo, useRef, useState } from "react";
import { marked } from "marked";
import DOMPurify from "dompurify";
import team from "./team.generated.json";
import { MODEL_LABEL, getConfig, route, setPassword, stream } from "./api.js";

const ORCH = team.orchestrator;
const STORE = "sa-chats-v1";
const md = (t) => ({ __html: DOMPurify.sanitize(marked.parse(t || "", { breaks: true })) });

const STARTERS = {
  [ORCH]: ["What should I list first this December, and at what prices?",
           "How do we triple profit without raising prices?",
           "Plan my week: sourcing, photos, listing, shipping."],
  "reseller-domain-expert": ["Which categories sell fastest on Poshmark in winter?", "When should I use eBay instead of Poshmark?"],
  "product-manager": ["What's the next feature we should build, and why?"],
  "ux-designer": ["Review the add-item flow on a phone. What would you cut?"],
  "tax-finance-advisor": ["What records do I need for 1099-K at year end?"],
  "data-analyst": ["Which numbers should I track weekly?"],
  "legal-compliance-advisor": ["Is using a crosslister allowed on each platform?"],
};

function Avatar({ a, size = 36 }) {
  return <span className={`avatar c-${a.color}`} style={{ width: size, height: size }} aria-hidden="true">{a.first[0]}</span>;
}

function Badge({ model }) {
  return <span className="badge">{MODEL_LABEL[model] || model}</span>;
}

function loadChats() {
  try { return JSON.parse(localStorage.getItem(STORE)) || {}; } catch { return {}; }
}

export default function App() {
  const [active, setActive] = useState(ORCH);
  const [chats, setChats] = useState(loadChats);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [needPw, setNeedPw] = useState(false);
  const [pw, setPw] = useState("");
  const [menu, setMenu] = useState(false);
  const abort = useRef(null);
  const endRef = useRef(null);

  const agent = team.agents[active];
  const thread = chats[active] || [];

  useEffect(() => { getConfig().then((c) => c.passwordRequired && !sessionStorage.getItem("sa-password") && setNeedPw(true)); }, []);
  useEffect(() => { localStorage.setItem(STORE, JSON.stringify(chats)); }, [chats]);
  useEffect(() => { endRef.current?.scrollIntoView({ block: "end" }); }, [thread.length, active]);

  // Update the last message of a thread.
  const patchLast = (slug, fn) => setChats((c) => {
    const t = [...(c[slug] || [])]; t[t.length - 1] = fn(t[t.length - 1]); return { ...c, [slug]: t };
  });

  // History sent to the API: user questions and final answers only.
  const history = (t) => t.filter((m) => m.content && !m.error).map((m) => ({ role: m.role, content: m.content }));

  async function send(text) {
    const q = (text ?? input).trim();
    if (!q || busy) return;
    const slug = active;
    const prior = chats[slug] || [];
    const messages = [...history(prior), { role: "user", content: q }];
    setInput("");
    setBusy(true);
    const ctrl = new AbortController(); abort.current = ctrl;
    setChats((c) => ({ ...c, [slug]: [...prior, { role: "user", content: q }, { role: "assistant", content: "", pending: true, team: slug === ORCH ? { stage: "routing", experts: [] } : null }] }));
    try {
      if (slug !== ORCH) {
        await stream({ mode: "expert", expert: slug, messages }, (t) => patchLast(slug, (m) => ({ ...m, content: t })), ctrl.signal);
      } else {
        const r = await route(messages, ctrl.signal);
        const experts = r.experts.map((s) => ({ slug: s, text: "", done: false }));
        patchLast(slug, (m) => ({ ...m, team: { stage: "experts", reason: r.reason, experts } }));
        const answers = await Promise.all(r.experts.map((s) =>
          stream({ mode: "expert", expert: s, messages }, (t) => patchLast(slug, (m) => ({
            ...m, team: { ...m.team, experts: m.team.experts.map((e) => e.slug === s ? { ...e, text: t } : e) },
          })), ctrl.signal)
            .then((t) => { patchLast(slug, (m) => ({ ...m, team: { ...m.team, experts: m.team.experts.map((e) => e.slug === s ? { ...e, done: true } : e) } })); return { slug: s, text: t }; })
            .catch((e) => { if (e.name === "AbortError") throw e; patchLast(slug, (m) => ({ ...m, team: { ...m.team, experts: m.team.experts.map((x) => x.slug === s ? { ...x, done: true, failed: e.message } : x) } })); return null; })));
        const good = answers.filter(Boolean);
        if (!good.length) throw new Error("None of the experts could answer. Try again in a moment.");
        patchLast(slug, (m) => ({ ...m, team: { ...m.team, stage: "synthesis" } }));
        await stream({ mode: "synthesize", messages, answers: good }, (t) => patchLast(slug, (m) => ({ ...m, content: t })), ctrl.signal);
        patchLast(slug, (m) => ({ ...m, team: { ...m.team, stage: "done" } }));
      }
      patchLast(slug, (m) => ({ ...m, pending: false }));
    } catch (e) {
      if (e.status === 401) { setNeedPw(true); }
      const msg = e.name === "AbortError" ? "Stopped." : e.message;
      patchLast(slug, (m) => ({ ...m, pending: false, error: msg, content: m.content }));
    } finally {
      setBusy(false); abort.current = null;
    }
  }

  const groups = useMemo(() => team.groups, []);

  return (
    <div className="app">
      <aside className={`sidebar ${menu ? "open" : ""}`}>
        <div className="brand">
          <div className="wordmark">Second Atelier</div>
          <div className="sub">The Studio · AI expert team</div>
        </div>
        <nav aria-label="Experts">
          {groups.map((g) => (
            <section key={g.label}>
              <h2>{g.label}</h2>
              {g.agents.map((s) => {
                const a = team.agents[s];
                return (
                  <button key={s} className={`agent ${s === active ? "on" : ""}`} onClick={() => { setActive(s); setMenu(false); }}
                    aria-current={s === active ? "true" : undefined}>
                    <Avatar a={a} />
                    <span className="who">
                      <span className="name">{s === ORCH ? "Ask the whole team" : a.first}</span>
                      <span className="role">{s === ORCH ? `${a.first} · ${a.role}` : a.role}</span>
                    </span>
                    <Badge model={a.model} />
                  </button>
                );
              })}
            </section>
          ))}
        </nav>
        <footer className="side-foot">
          <a href="/studio.html">About the studio →</a>
          <p>AI agents, not people. Not legal or tax advice.</p>
        </footer>
      </aside>

      <main className="main">
        <header className="top">
          <button className="menu-btn" onClick={() => setMenu(!menu)} aria-label="Show experts">☰</button>
          <Avatar a={agent} size={44} />
          <div className="title">
            <h1>{active === ORCH ? "Ask the whole team" : `${agent.first}`} <Badge model={agent.model} /></h1>
            <p>{active === ORCH ? `${agent.first}, ${agent.role}, picks the right experts and combines their answers.` : `${agent.role} — ${agent.voice}`}</p>
          </div>
          {thread.length > 0 && !busy && (
            <button className="ghost" onClick={() => setChats((c) => ({ ...c, [active]: [] }))}>New chat</button>
          )}
        </header>

        <div className="thread" aria-live="polite">
          {thread.length === 0 && (
            <div className="empty">
              <p className="eyebrow">{agent.role}</p>
              <h2>{active === ORCH ? "Chosen with a designer's eye." : agent.style}</h2>
              <div className="starters">
                {(STARTERS[active] || STARTERS[ORCH]).map((s) => <button key={s} onClick={() => send(s)}>{s}</button>)}
              </div>
            </div>
          )}
          {thread.map((m, i) => m.role === "user"
            ? <div key={i} className="msg user"><div className="bubble">{m.content}</div></div>
            : <div key={i} className="msg bot">
                {m.team && <TeamPanel t={m.team} />}
                {m.content && <div className="answer" dangerouslySetInnerHTML={md(m.content)} />}
                {m.pending && !m.content && (!m.team || m.team.stage === "synthesis") && <div className="typing">{agent.first} is writing…</div>}
                {m.error && <div className="error" role="alert">{m.error}</div>}
              </div>)}
          <div ref={endRef} />
        </div>

        <form className="composer" onSubmit={(e) => { e.preventDefault(); send(); }}>
          <textarea value={input} onChange={(e) => setInput(e.target.value)} rows={2} maxLength={8000}
            placeholder={active === ORCH ? "Ask the whole team…" : `Ask ${agent.first}…`}
            onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }} aria-label="Your question" />
          {busy
            ? <button type="button" className="stop" onClick={() => abort.current?.abort()}>Stop</button>
            : <button type="submit" disabled={!input.trim()}>Send</button>}
        </form>
      </main>

      {needPw && (
        <div className="modal" role="dialog" aria-modal="true" aria-labelledby="pw-h">
          <form onSubmit={(e) => { e.preventDefault(); setPassword(pw); setNeedPw(false); }}>
            <h2 id="pw-h">Team password</h2>
            <p>This studio is private. Enter the password to chat.</p>
            <input type="password" value={pw} onChange={(e) => setPw(e.target.value)} autoFocus aria-label="Password" />
            <button type="submit" disabled={!pw}>Enter</button>
          </form>
        </div>
      )}
    </div>
  );
}

function TeamPanel({ t }) {
  if (t.stage === "routing") return <div className="team-status">Céleste is choosing the right experts…</div>;
  return (
    <div className="team">
      <div className="team-status">
        {t.stage === "experts" ? "The experts are working…" : t.stage === "synthesis" ? "Céleste is combining their answers…" : "Consulted"}
        <span className="chips">
          {t.experts.map((e) => { const a = team.agents[e.slug]; return (
            <span key={e.slug} className={`chip ${e.done ? "done" : ""} ${e.failed ? "failed" : ""}`}><Avatar a={a} size={20} />{a.first}</span>); })}
        </span>
      </div>
      {t.experts.map((e) => { const a = team.agents[e.slug]; return (e.text || e.failed) && (
        <details key={e.slug} className="expert-note">
          <summary><Avatar a={a} size={22} /> {a.first} · {a.role} {!e.done && <em>writing…</em>}</summary>
          {e.failed ? <p className="error">{e.failed}</p> : <div dangerouslySetInnerHTML={md(e.text)} />}
        </details>); })}
    </div>
  );
}
