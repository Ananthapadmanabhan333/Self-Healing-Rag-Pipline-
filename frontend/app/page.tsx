"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Terminal, Shield, Cpu, Activity, ArrowRight } from "lucide-react";

export default function Home() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Proactively inspect local token state to manage session gateways
    const token = localStorage.getItem("rag_auth_token");
    if (token) {
      router.push("/dashboard");
    } else {
      setLoading(false);
    }
  }, [router]);

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center bg-[#090d16]">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-t-[#00f2fe] border-slate-800" />
      </div>
    );
  }

  return (
    <div className="relative min-h-screen flex flex-col justify-between overflow-hidden">
      {/* Decorative Glowing Orbs */}
      <div className="absolute top-[-10%] left-[-10%] w-[40rem] h-[40rem] rounded-full bg-[#00f2fe]/5 blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[40rem] h-[40rem] rounded-full bg-[#d500f9]/5 blur-[120px] pointer-events-none" />

      {/* Navigation Header */}
      <header className="w-full max-w-7xl mx-auto px-6 py-6 flex items-center justify-between z-10">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center glow-border">
            <Cpu className="h-6 w-6 text-[#00f2fe]" />
          </div>
          <span className="font-semibold text-lg tracking-wider font-outfit uppercase bg-gradient-to-r from-white via-slate-200 to-slate-400 bg-clip-text text-transparent">
            Self-Healing RAG
          </span>
        </div>
        <button
          onClick={() => router.push("/login")}
          className="px-5 py-2 rounded-xl text-sm font-medium border border-slate-800 bg-slate-950/40 hover:bg-slate-900 hover:border-slate-700 transition duration-300"
        >
          Sign In
        </button>
      </header>

      {/* Hero Section */}
      <main className="flex-1 flex flex-col justify-center items-center px-6 py-12 z-10 max-w-4xl mx-auto text-center">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-950/60 border border-slate-800 text-xs font-semibold tracking-wider text-[#00f2fe] uppercase mb-8 shadow-inner animate-pulse-fast">
          <Shield className="h-3.5 w-3.5" />
          Enterprise-Grade Autonomous AI
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight font-outfit mb-6 bg-gradient-to-b from-white via-slate-100 to-slate-400 bg-clip-text text-transparent leading-none">
          Autonomous Retrieval <br />
          <span className="bg-gradient-to-r from-[#00f2fe] to-[#4facfe] bg-clip-text text-transparent text-glow">
            Self-Healing Intelligence
          </span>
        </h1>

        <p className="text-slate-400 text-base sm:text-lg max-w-2xl mb-10 leading-relaxed font-light">
          A modular, observable, cloud-native RAG platform. Retreives, critiques, 
          and self-corrects hallucinations using multi-agent state graph orchestration.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center items-center w-full">
          <button
            onClick={() => router.push("/login")}
            className="group relative flex items-center justify-center gap-2 px-8 py-3.5 rounded-xl font-medium text-slate-950 bg-gradient-glow hover:shadow-[0_0_30px_rgba(0,242,254,0.3)] transition duration-300 font-outfit"
          >
            Enter Control Center
            <ArrowRight className="h-4.5 w-4.5 group-hover:translate-x-1 transition-transform" />
          </button>
        </div>

        {/* Dynamic Architectural Highlights */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6 w-full max-w-4xl mt-20 border-t border-slate-800/80 pt-10">
          <div className="flex flex-col items-center p-4 rounded-2xl glass-panel">
            <Cpu className="h-6 w-6 text-[#00f2fe] mb-2" />
            <span className="text-xs font-bold uppercase text-slate-400">8 Orchestrated Agents</span>
          </div>
          <div className="flex flex-col items-center p-4 rounded-2xl glass-panel">
            <Shield className="h-6 w-6 text-accent-green mb-2" />
            <span className="text-xs font-bold uppercase text-slate-400">Zero Hallucinations</span>
          </div>
          <div className="flex flex-col items-center p-4 rounded-2xl glass-panel">
            <Activity className="h-6 w-6 text-accent-orange mb-2" />
            <span className="text-xs font-bold uppercase text-slate-400">Live Trace Tree</span>
          </div>
          <div className="flex flex-col items-center p-4 rounded-2xl glass-panel">
            <Terminal className="h-6 w-6 text-accent-purple mb-2" />
            <span className="text-xs font-bold uppercase text-slate-400">Microsecond Scopes</span>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="w-full text-center py-6 border-t border-slate-900/60 z-10">
        <span className="text-xs text-slate-600 tracking-wider">
          © 2026 Enterprise Self-Healing Knowledge Operating System. All rights reserved.
        </span>
      </footer>
    </div>
  );
}
