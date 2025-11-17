// App.js
import React, { useState } from "react";
import "./App.css";

const API_BASE = process.env.REACT_APP_API_BASE || "http://127.0.0.1:8000";

function prettyJSON(v) {
  try {
    return JSON.stringify(v, null, 2);
  } catch {
    return String(v);
  }
}

function downloadJSON(obj, filename = "correction.json") {
  const blob = new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

function FieldCard({ title, value, onChange }) {
  return (
    <div className="card">
      <h3>{title}</h3>
      <textarea
        rows={Math.min(6, Math.max(3, (value || "").toString().split("\n").length))}
        className="card-textarea"
        value={Array.isArray(value) ? value.join("\n") : value || ""}
        onChange={(e) => {
          const text = e.target.value;
          // preserve arrays as newline-separated
          if (Array.isArray(value)) onChange(text.split("\n").map((s) => s.trim()).filter(Boolean));
          else onChange(text);
        }}
      />
    </div>
  );
}

function App() {
  const [sentence, setSentence] = useState("");
  const [subject, setSubject] = useState("English");
  const [cls, setCls] = useState("1");
  const [loading, setLoading] = useState(false);
  const [resp, setResp] = useState(null);
  const [error, setError] = useState(null);

  // editable fields for teacher corrections
  const [mathQ, setMathQ] = useState([]);
  const [evsQ, setEvsQ] = useState([]);
  const [engQ, setEngQ] = useState([]);
  const [drawPrompt, setDrawPrompt] = useState("");

  async function handleGenerate(e) {
    e && e.preventDefault();
    if (!sentence.trim()) return;
    setLoading(true);
    setResp(null);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/api/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sentence, subject, cls }),
      });
      const j = await res.json();
      if (!res.ok) {
        setError(j.detail || "Server error");
      } else {
        setResp(j);
        // populate editable fields from returned JSON (if available)
        const g = j.generated || {};
        setMathQ(Array.isArray(g.math_questions) ? g.math_questions : (g.math_questions ? [g.math_questions] : []));
        setEvsQ(Array.isArray(g.evs_questions_and_story) ? g.evs_questions_and_story : (g.evs_questions_and_story ? [g.evs_questions_and_story] : []));
        setEngQ(Array.isArray(g.english_questions_and_story) ? g.english_questions_and_story : (g.english_questions_and_story ? [g.english_questions_and_story] : []));
        setDrawPrompt(g.drawing_prompt || "");
      }
    } catch (err) {
      setError(String(err));
    } finally {
      setLoading(false);
    }
  }

  async function handleSaveCorrection() {
    // build correction object
    const corrected = {
      input: `Generate activities for class ${cls} subject ${subject}: ${sentence}`,
      corrected_output: {
        math_questions: mathQ,
        evs_questions_and_story: evsQ,
        english_questions_and_story: engQ,
        drawing_prompt: drawPrompt,
      },
      meta: { subject, class: cls, source: "frontend" },
      timestamp: new Date().toISOString(),
    };

    // try POSTing to backend save endpoint
    try {
      const res = await fetch(`${API_BASE}/api/save_correction`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(corrected),
      });
      if (res.ok) {
        alert("Saved correction to server.");
      } else {
        // fallback: download JSON
        const j = await res.json().catch(() => ({}));
        console.warn("Server save failed:", j);
        if (window.confirm("Server save failed. Download correction JSON locally?")) {
          downloadJSON(corrected, `correction_${Date.now()}.json`);
        }
      }
    } catch (err) {
      // offline fallback: download JSON file
      console.warn("Save request error:", err);
      if (window.confirm("Could not reach server. Download correction JSON locally?")) {
        downloadJSON(corrected, `correction_${Date.now()}.json`);
      }
    }
  }

  // quick selection of sample sentences (optional)
  const sampleSentences = [
    "The crow is drinking water from the pot.",
    "A frog lives in the pond and eats insects.",
    "Ramu goes to school every day.",
    "There are three apples on the plate."
  ];

  return (
    <div className="container">
      <header>
        <h1>Kid Activities Generator — Frontend</h1>
        <p className="muted">Connects to your local backend at <code>{API_BASE}</code></p>
      </header>

      <main>
        <section className="panel">
          <form onSubmit={handleGenerate}>
            <label className="label">Sentence (paste or type)</label>
            <textarea value={sentence} onChange={(e) => setSentence(e.target.value)} rows={3} className="input" />
            <div className="row">
              <div className="field">
                <label>Subject</label>
                <select value={subject} onChange={(e) => setSubject(e.target.value)} className="select">
                  <option>English</option>
                  <option>Kannada</option>
                  <option>Math</option>
                  <option>EVS</option>
                </select>
              </div>
              <div className="field">
                <label>Class</label>
                <select value={cls} onChange={(e) => setCls(e.target.value)} className="select">
                  <option>1</option>
                  <option>2</option>
                  <option>3</option>
                </select>
              </div>
              <div className="field actions">
                <button className="btn primary" type="submit" disabled={loading}>
                  {loading ? "Generating..." : "Generate"}
                </button>
                <button type="button" className="btn" onClick={() => { setSentence(""); setResp(null); setError(null); }}>
                  Clear
                </button>
              </div>
            </div>
          </form>

          <div className="samples">
            <small>Sample sentences:</small>
            {sampleSentences.map((s) => (
              <button key={s} onClick={() => setSentence(s)} className="sample-btn">{s}</button>
            ))}
          </div>
        </section>

        {error && <section className="panel error">Error: {String(error)}</section>}

        {resp && resp.success && (
          <>
            <section className="panel results-grid">
              <div className="result">
                <h2>Math Questions</h2>
                <pre className="result-pre">{prettyJSON(resp.generated.math_questions || mathQ)}</pre>
              </div>
              <div className="result">
                <h2>EVS Questions & Story</h2>
                <pre className="result-pre">{prettyJSON(resp.generated.evs_questions_and_story || evsQ)}</pre>
              </div>
              <div className="result">
                <h2>English Questions & Story</h2>
                <pre className="result-pre">{prettyJSON(resp.generated.english_questions_and_story || engQ)}</pre>
              </div>
              <div className="result">
                <h2>Drawing Prompt</h2>
                <pre className="result-pre">{prettyJSON(resp.generated.drawing_prompt || drawPrompt)}</pre>
              </div>
            </section>

            <section className="panel editable">
              <h2>Teacher — Edit & Save Correction</h2>
              <p className="muted">Edit the generated content below and press <strong>Save Correction</strong>. If your backend exposes <code>/api/save_correction</code> the correction will be posted there. Otherwise the app will let you download the correction as a JSON file.</p>

              <div className="edit-grid">
                <FieldCard title="Math Questions (one per line)" value={mathQ} onChange={setMathQ} />
                <FieldCard title="EVS Questions & Story (one per line)" value={evsQ} onChange={setEvsQ} />
                <FieldCard title="English Questions & Story (one per line)" value={engQ} onChange={setEngQ} />
                <div className="card">
                  <h3>Drawing Prompt</h3>
                  <textarea className="card-textarea" rows={4} value={drawPrompt} onChange={(e) => setDrawPrompt(e.target.value)} />
                </div>
              </div>

              <div style={{ marginTop: 12 }}>
                <button className="btn primary" onClick={handleSaveCorrection}>Save Correction</button>
                <button className="btn" onClick={() => {
                  const backup = { input: sentence, correction: { math_questions: mathQ, evs: evsQ, english: engQ, drawing_prompt: drawPrompt }, metadata: { subject, class: cls } };
                  downloadJSON(backup, `correction_backup_${Date.now()}.json`);
                }}>Download Correction</button>
              </div>
            </section>
          </>
        )}

        <section style={{marginTop:18}} className="panel muted">
          <small>Tip: If you want server-side saving you'll need to add a backend endpoint <code>/api/save_correction</code> that accepts a POST JSON body and appends to <code>human_corrections.jsonl</code>. Ask me and I'll provide that server endpoint code.</small>
        </section>
      </main>

      <footer>
        <small className="muted">Local app — connects to backend running at {API_BASE}. Last updated: {new Date().toLocaleString()}</small>
      </footer>
    </div>
  );
}

export default App;
