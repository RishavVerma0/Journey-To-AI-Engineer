import { useEffect, useRef, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const OWNER = "Rishav Verma"; // <- change this
const SUGGESTIONS = [
  "What are your strongest skills?",
  "Tell me about your best project",
  "What is your education background?",
];
const WELCOME = {
  role: "assistant",
  content: `Hi! I'm the AI version of ${OWNER}. Ask me about my skills, projects or experience. I only answer from my real profile.`,
};

export default function App() {
  const [tab, setTab] = useState("chat");
  const [dark, setDark] = useState(() => localStorage.getItem("theme") === "dark");

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);

  return (
    <div className="app">
      <header>
        <div>
          <h1>{OWNER}</h1>
          <p>Ask my AI anything about my work</p>
        </div>
        <button className="ghost" onClick={() => setDark(!dark)} aria-label="Toggle dark mode">
          {dark ? "Light" : "Dark"}
        </button>
      </header>
      <nav>
        <button className={tab === "chat" ? "active" : ""} onClick={() => setTab("chat")}>Chat</button>
        <button className={tab === "match" ? "active" : ""} onClick={() => setTab("match")}>Job fit</button>
      </nav>
      {tab === "chat" ? <Chat /> : <JobMatch />}
    </div>
  );
}

function Chat() {
  const [messages, setMessages] = useState([WELCOME]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  // auto-scroll whenever messages change
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send(text) {
    const question = (text ?? input).trim();
    if (!question || loading) return;

    const history = [...messages.filter((m) => m !== WELCOME), { role: "user", content: question }];
    setMessages([...messages, { role: "user", content: question }, { role: "assistant", content: "" }]);
    setInput("");
    setLoading(true);

    try {
      const res = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: history }), // memory: whole conversation
      });
      if (!res.ok || !res.body) throw new Error("Request failed");

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let answer = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        answer += decoder.decode(value, { stream: true });
        setMessages((prev) => [...prev.slice(0, -1), { role: "assistant", content: answer }]);
      }
    } catch {
      setMessages((prev) => [
        ...prev.slice(0, -1),
        { role: "assistant", content: "Could not reach the server. If it was idle, wait ~30 seconds and try again." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function onKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <main className="chat">
      <div className="messages">
        {messages.map((m, i) => (
          <Bubble key={i} m={m} streaming={loading && i === messages.length - 1} />
        ))}
        {messages.length === 1 && (
          <div className="chips">
            {SUGGESTIONS.map((s) => (
              <button key={s} onClick={() => send(s)}>{s}</button>
            ))}
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      <div className="composer">
        <textarea
          rows={1}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder="Ask a question… (Enter to send, Shift+Enter for new line)"
        />
        <button onClick={() => send()} disabled={loading || !input.trim()}>Send</button>
        <button className="ghost" onClick={() => setMessages([WELCOME])} disabled={loading}>Clear</button>
      </div>
    </main>
  );
}

function Bubble({ m, streaming }) {
  const [copied, setCopied] = useState(false);
  const waiting = streaming && !m.content;

  function copy() {
    navigator.clipboard.writeText(m.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1200);
  }

  return (
    <div className={`bubble ${m.role}`}>
      {waiting ? (
        <span className="dots"><i /><i /><i /></span>
      ) : (
        <span className={streaming ? "typing" : ""}>{m.content}</span>
      )}
      {m.role === "assistant" && m.content && !streaming && (
        <button className="copy" onClick={copy}>{copied ? "Copied" : "Copy"}</button>
      )}
    </div>
  );
}

function JobMatch() {
  const [jd, setJd] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function analyse() {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch(`${API}/match`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ job_description: jd }),
      });
      if (!res.ok) throw new Error();
      setResult(await res.json());
    } catch {
      setError("Could not analyse this job description. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="match">
      <textarea
        rows={8}
        value={jd}
        onChange={(e) => setJd(e.target.value)}
        placeholder="Paste a job description here (at least a few lines)…"
      />
      <button onClick={analyse} disabled={loading || jd.trim().length < 20}>
        {loading ? "Analysing…" : "How well do you fit?"}
      </button>
      {error && <p className="error">{error}</p>}
      {result && (
        <section className="result">
          <div className="score">
            <strong>{result.fit_score}</strong>
            <span>/100 · {result.verdict}</span>
          </div>
          <p>{result.summary}</p>
          <h3>Strengths</h3>
          <ul>{result.strengths.map((s, i) => <li key={i}>{s}</li>)}</ul>
          <h3>Skill gaps</h3>
          <ul>{result.skill_gaps.map((s, i) => <li key={i}>{s}</li>)}</ul>
          <h3>Worth interviewing?</h3>
          <p><b>{result.interview_recommendation}</b></p>
        </section>
      )}
    </main>
  );
}