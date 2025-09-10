import React, { useState, useRef, useEffect } from "react";
const SAMPLE_QUERIES = [
  "Find Python developers with 3+ years experience",
  "Who has worked on healthcare projects?",
  "Suggest people for a React Native project",
  "Find developers who know both AWS and Docker",
  "List available developers with more than 5 years experience",
  "Show people who worked on e-commerce projects",
  "Who knows AWS and is available?",
  "Find ML/NLP engineers with experience in healthcare"
];
export default function App() {
  const [query, setQuery] = useState("");
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const boxRef = useRef(null);
  useEffect(()=>{ if(boxRef.current) boxRef.current.scrollTop = boxRef.current.scrollHeight; }, [history]);
  async function send(q) {
    if(!q) return;
    setLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({query: q, top_k: 8})
      });
      if(!res.ok) throw new Error("API error "+res.status);
      const data = await res.json();
      setHistory(h=>[{type:"user", text:q}, {type:"bot", data} , ...h]);
    } catch(e){
      setHistory(h=>[{type:"user", text:q}, {type:"error", text: e.message}, ...h]);
    } finally { setLoading(false); }
    setQuery("");
  }
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-4">HR Assistant Chatbot</h1>
        <div className="grid grid-cols-3 gap-4">
          <div className="col-span-2">
            <div className="bg-white p-4 rounded-xl shadow-sm mb-4">
              <div className="flex gap-2">
                <input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Type your HR query..." className="flex-1 border rounded px-3 py-2" />
                <button onClick={()=>send(query)} className="bg-indigo-600 text-white px-4 py-2 rounded" disabled={loading}>{loading? "Searching...":"Ask"}</button>
              </div>
              <div className="text-sm text-gray-500 mt-3">Try sample queries:</div>
              <div className="flex gap-2 mt-2 flex-wrap">
                {SAMPLE_QUERIES.map((s,i)=>(<button key={i} onClick={()=>send(s)} className="text-sm px-3 py-1 border rounded bg-gray-100">{s}</button>))}
              </div>
            </div>
            <div ref={boxRef} className="space-y-4 max-h-[60vh] overflow-auto p-2">
              {history.length===0 && <div className="text-gray-500">No conversation yet — try a sample query.</div>}
              {history.map((h, idx)=>{
                if(h.type==="user") return <div key={idx} className="text-right"><div className="inline-block bg-indigo-600 text-white px-4 py-2 rounded-xl">{h.text}</div></div>
                if(h.type==="error") return <div key={idx} className="text-left text-red-600">{h.text}</div>
                const d = h.data;
                return (
                  <div key={idx} className="bg-white p-4 rounded-xl shadow-sm">
                    <div className="mb-2 text-sm text-gray-600">Parsed: <code>{JSON.stringify(d.parsed)}</code></div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {d.recommendations.map(r=> (
                        <div key={r.id} className="border rounded p-3">
                          <div className="font-semibold">{r.name} <span className="text-xs text-gray-500">({r.experience_years} yrs) - {r.availability}</span></div>
                          <div className="text-sm text-gray-700 mt-1">Skills: {r.skills.join(", ")}</div>
                          <div className="text-sm text-gray-500 mt-2">Projects: {r.projects.join(", ")}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
          <div>
            <div className="bg-white p-4 rounded-xl shadow-sm mb-4">
              <h2 className="font-semibold mb-2">Quick Actions</h2>
              <button onClick={async ()=>{ await send("Find developers who know both AWS and Docker and are available");}} className="w-full text-left px-3 py-2 border rounded mb-2">AWS + Docker (available)</button>
              <button onClick={async ()=>{ await send("List available developers with more than 5 years experience");}} className="w-full text-left px-3 py-2 border rounded mb-2">Experienced (5+ yrs)</button>
              <button onClick={async ()=>{ await send("Show people who worked on e-commerce projects");}} className="w-full text-left px-3 py-2 border rounded mb-2">E-commerce</button>
              <button onClick={async ()=>{ await send("Find ML/NLP engineers with experience in healthcare");}} className="w-full text-left px-3 py-2 border rounded mb-2">ML/NLP (Healthcare)</button>
              <div className="text-xs text-gray-500 mt-3">Note: Backend must be running at http://127.0.0.1:8000</div>
            </div>
            <div className="bg-white p-4 rounded-xl shadow-sm">
              <h3 className="font-semibold mb-2">Settings</h3>
              <div className="text-sm text-gray-600">Top K results: 8 (adjust in code)</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}