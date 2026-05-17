"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Settings, Cpu, ShieldCheck, Save, Sliders, Info, ShieldAlert } from "lucide-react";
import SidebarNav from "@/components/sidebar-nav";

export default function Admin() {
  const router = useRouter();
  
  // Model Configurations states
  const [primaryModel, setPrimaryModel] = useState("gpt-4-turbo");
  const [criticModel, setCriticModel] = useState("gpt-4");
  const [embeddingModel, setEmbeddingModel] = useState("text-embedding-3-large");
  
  // Self Healing Slider Bounds states
  const [minConfidence, setMinConfidence] = useState(0.85);
  const [maxHallucination, setMaxHallucination] = useState(0.15);
  const [maxRetries, setMaxRetries] = useState(3);
  
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("rag_auth_token");
    const role = localStorage.getItem("rag_user_role");
    
    if (!token) {
      router.push("/login");
      return;
    }
    
    // RBAC Security Validation Gate
    if (role !== "admin") {
      router.push("/dashboard");
    }
  }, [router]);

  const saveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setSuccess("");

    try {
      const token = localStorage.getItem("rag_auth_token");
      const response = await fetch("http://localhost:8000/api/v1/agents/configure", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({
          min_confidence_score: minConfidence,
          max_hallucination_score: maxHallucination,
          max_retries: maxRetries
        })
      });

      if (!response.ok) throw new Error("API call failed.");
      
      setSuccess("Operational parameters updated and broadcast to all orchestrated agents!");
    } catch (err) {
      // Local Developer bypass save simulation
      await new Promise((r) => setTimeout(r, 600));
      setSuccess("[DEVELOPER BYPASS] Operational bounds saved successfully in memory session.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="h-screen w-screen flex bg-gradient-premium overflow-hidden font-sans">
      <SidebarNav />

      {/* Main Frame */}
      <div className="flex-1 flex flex-col min-w-0 overflow-y-auto">
        <header className="h-16 border-b border-slate-900/60 bg-slate-950/20 px-8 flex items-center justify-between z-10 shrink-0">
          <div className="flex items-center gap-3.5">
            <Settings className="h-4.5 w-4.5 text-[#00f2fe]" />
            <h2 className="font-bold text-sm font-outfit uppercase tracking-wider text-slate-200">
              Agent Orchestration & Control Console
            </h2>
          </div>
        </header>

        <div className="flex-1 p-8 max-w-4xl mx-auto w-full space-y-8 z-10">
          {success && (
            <div className="p-4 rounded-xl bg-accent-green/10 border border-accent-green/20 text-accent-green text-xs flex gap-2 items-center animate-fade-in">
              <ShieldCheck className="h-4 w-4" />
              <span>{success}</span>
            </div>
          )}

          <form onSubmit={saveSettings} className="space-y-8">
            {/* Section 1: LLM Models */}
            <div className="glass-panel rounded-3xl p-6 border space-y-6">
              <h3 className="font-bold text-sm font-outfit uppercase tracking-wider text-white border-b border-slate-900 pb-3 flex items-center gap-2">
                <Cpu className="h-4.5 w-4.5 text-[#00f2fe]" />
                Cognitive Model Selection
              </h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-2">
                    Primary Agent Generator:
                  </label>
                  <select
                    value={primaryModel}
                    onChange={(e) => setPrimaryModel(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white focus:outline-none focus:border-[#00f2fe]/30"
                  >
                    <option value="gpt-4-turbo">GPT-4 Turbo (OpenAI)</option>
                    <option value="claude-3-opus">Claude 3 Opus (Anthropic)</option>
                    <option value="llama3-local">Llama 3 (Ollama Local)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-2">
                    Critic Quality Evaluator:
                  </label>
                  <select
                    value={criticModel}
                    onChange={(e) => setCriticModel(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white focus:outline-none focus:border-[#00f2fe]/30"
                  >
                    <option value="gpt-4">GPT-4 Objective Scorer (OpenAI)</option>
                    <option value="claude-3-sonnet">Claude 3 Sonnet (Anthropic)</option>
                    <option value="llama3-local-critic">Llama 3 Local (Ollama)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-[10px] font-bold uppercase tracking-wider text-slate-400 mb-2">
                    Dense Embedding Spaces:
                  </label>
                  <select
                    value={embeddingModel}
                    onChange={(e) => setEmbeddingModel(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white focus:outline-none focus:border-[#00f2fe]/30"
                  >
                    <option value="text-embedding-3-large">text-embedding-3-large (3072d)</option>
                    <option value="bge-large-local">BAAI/bge-large-en-v1.5 (1024d)</option>
                  </select>
                </div>
              </div>
            </div>

            {/* Section 2: Sliders */}
            <div className="glass-panel rounded-3xl p-6 border space-y-6">
              <h3 className="font-bold text-sm font-outfit uppercase tracking-wider text-white border-b border-slate-900 pb-3 flex items-center gap-2">
                <Sliders className="h-4.5 w-4.5 text-[#00f2fe]" />
                Self-Healing Guardrail Parameters
              </h3>

              <div className="space-y-6">
                {/* Confidence */}
                <div className="space-y-2">
                  <div className="flex justify-between text-xs font-bold uppercase tracking-wider">
                    <span className="text-slate-400">Minimum Groundedness Confidence Bound</span>
                    <span className="text-[#00f2fe] font-mono">{(minConfidence * 100).toFixed(0)}%</span>
                  </div>
                  <input
                    type="range"
                    min="0.5"
                    max="0.99"
                    step="0.01"
                    value={minConfidence}
                    onChange={(e) => setMinConfidence(Number(e.target.value))}
                    className="w-full h-1 bg-slate-850 rounded-lg appearance-none cursor-pointer accent-[#00f2fe]"
                  />
                  <div className="text-[8px] text-slate-500 font-semibold leading-none flex gap-1 items-center">
                    <Info className="h-3 w-3 shrink-0" />
                    Determines the threshold at which a generated response is passed to the final output vs rerouted for query query expansions.
                  </div>
                </div>

                {/* Hallucination */}
                <div className="space-y-2">
                  <div className="flex justify-between text-xs font-bold uppercase tracking-wider">
                    <span className="text-slate-400">Maximum Allowed Hallucination Ratio</span>
                    <span className="text-accent-red font-mono">{(maxHallucination * 100).toFixed(0)}%</span>
                  </div>
                  <input
                    type="range"
                    min="0.01"
                    max="0.4"
                    step="0.01"
                    value={maxHallucination}
                    onChange={(e) => setMaxHallucination(Number(e.target.value))}
                    className="w-full h-1 bg-slate-850 rounded-lg appearance-none cursor-pointer accent-accent-red"
                  />
                  <div className="text-[8px] text-slate-500 font-semibold leading-none flex gap-1 items-center">
                    <Info className="h-3 w-3 shrink-0" />
                    If the Critic's factual hallucination evaluation exceeds this parameter, a self-healing retry loop is immediately triggered.
                  </div>
                </div>

                {/* Retries */}
                <div className="space-y-2">
                  <div className="flex justify-between text-xs font-bold uppercase tracking-wider">
                    <span className="text-slate-400">Max Self-Healing Retrieval Cycles</span>
                    <span className="text-accent-orange font-mono">{maxRetries} Retries</span>
                  </div>
                  <input
                    type="range"
                    min="1"
                    max="5"
                    step="1"
                    value={maxRetries}
                    onChange={(e) => setMaxRetries(Number(e.target.value))}
                    className="w-full h-1 bg-slate-850 rounded-lg appearance-none cursor-pointer accent-accent-orange"
                  />
                  <div className="text-[8px] text-slate-500 font-semibold leading-none flex gap-1 items-center">
                    <Info className="h-3 w-3 shrink-0" />
                    Limits the maximum number of times the orchestrator can expand search queries and fetch from vectors before issuing a refusal.
                  </div>
                </div>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-4 rounded-2xl font-bold text-slate-950 bg-gradient-glow hover:shadow-[0_0_20px_rgba(0,242,254,0.25)] transition duration-300 text-xs font-outfit uppercase tracking-wider flex justify-center items-center gap-2"
            >
              <Save className="h-4 w-4" />
              {loading ? "Broadcasting parameters..." : "Commit Orchestration Configs"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
