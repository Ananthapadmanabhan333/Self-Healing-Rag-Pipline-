"use client";

import { Cpu, ArrowRight, RotateCcw, AlertTriangle, ShieldCheck } from "lucide-react";

interface AgentGraphFlowProps {
  activeNode?: string;
  retryCount?: number;
}

export default function AgentGraphFlow({ activeNode = "", retryCount = 0 }: AgentGraphFlowProps) {
  // Map graph database strings to SVG node IDs
  const nodes = [
    { id: "query_rewriter", name: "Query Rewriter", icon: Cpu, desc: "Optimizes search query" },
    { id: "retrieval", name: "Retrieval Agent", icon: Cpu, desc: "Hybrid BM25 & Qdrant Search" },
    { id: "reranker", name: "Reranker Agent", icon: Cpu, desc: "Semantic Context compression" },
    { id: "generator", name: "Generator Agent", icon: Cpu, desc: "Formulates cited text drafts" },
    { id: "critic", name: "Critic Evaluator", icon: Cpu, desc: "Validates facts & hallucination" },
  ];

  const getBorderColor = (nodeId: string) => {
    if (activeNode === nodeId) return "border-[#00f2fe] glow-border agent-active-ring bg-slate-900";
    if (nodeId === "critic" && activeNode === "reflection") return "border-accent-orange bg-slate-950/20";
    return "border-slate-800 bg-slate-950/40";
  };

  const getTextColor = (nodeId: string) => {
    if (activeNode === nodeId) return "text-[#00f2fe] text-glow";
    return "text-slate-400";
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b border-slate-900 pb-3">
        <div className="flex items-center gap-2">
          <Cpu className="h-4.5 w-4.5 text-[#00f2fe]" />
          <h3 className="font-bold text-sm font-outfit uppercase tracking-wider text-white">
            Autonomous Graph Operations State Flow
          </h3>
        </div>
        {retryCount > 0 && (
          <div className="flex items-center gap-1.5 text-[10px] font-bold text-accent-orange uppercase tracking-wider animate-pulse bg-accent-orange/5 border border-accent-orange/10 px-2 py-1 rounded-md">
            <RotateCcw className="h-3 w-3" />
            Healing Loop Cycle {retryCount}
          </div>
        )}
      </div>

      {/* Main Linear RAG Pipeline Chain */}
      <div className="flex flex-col md:flex-row items-center justify-between gap-3 p-4 rounded-2xl bg-slate-950/20 border border-slate-900">
        {nodes.map((node, index) => {
          const Icon = node.icon;
          const isActive = activeNode === node.id;
          
          return (
            <div key={node.id} className="flex flex-col md:flex-row items-center gap-3 w-full md:w-auto">
              <div 
                className={`p-3.5 rounded-2xl border text-center transition-all duration-500 w-full md:w-36 shrink-0 relative ${getBorderColor(node.id)}`}
              >
                {isActive && (
                  <span className="absolute -top-2 left-1/2 -translate-x-1/2 px-2 py-0.5 rounded bg-[#00f2fe] text-[8px] font-black uppercase text-slate-950 tracking-wider">
                    EXECUTING
                  </span>
                )}
                <Icon className={`h-5 w-5 mx-auto mb-1.5 ${isActive ? "text-[#00f2fe]" : "text-slate-500"}`} />
                <div className={`text-[10px] font-bold uppercase tracking-wider ${getTextColor(node.id)}`}>
                  {node.name}
                </div>
                <div className="text-[8px] text-slate-500 font-medium leading-none mt-1">
                  {node.desc}
                </div>
              </div>
              
              {index < nodes.length - 1 && (
                <ArrowRight className="h-4 w-4 text-slate-700 hidden md:block shrink-0" />
              )}
            </div>
          );
        })}
      </div>

      {/* Self-Healing loop feedback visualizations */}
      {activeNode === "reflection" && (
        <div className="p-4 rounded-2xl bg-accent-orange/5 border border-accent-orange/20 animate-fade-in flex flex-col md:flex-row gap-4 items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center">
              <AlertTriangle className="h-5 w-5 text-accent-orange animate-pulse" />
            </div>
            <div>
              <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">
                Self-Healing Loop Engaged
              </h4>
              <p className="text-[10px] text-slate-400 mt-0.5 leading-relaxed">
                Critic rejected initial response bounds. Reflection Agent is building semantic feedback triggers to redirect the Query Rewriter.
              </p>
            </div>
          </div>
          <div className="flex gap-2 items-center text-[10px] font-bold text-accent-orange uppercase tracking-wider border border-accent-orange/20 px-3 py-1.5 rounded-xl bg-slate-900 shrink-0">
            <RotateCcw className="h-3.5 w-3.5 animate-spin" />
            Rerouting to Rewriter
          </div>
        </div>
      )}

      {activeNode === "final_response" && (
        <div className="p-4 rounded-2xl bg-accent-green/5 border border-accent-green/20 animate-fade-in flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center">
            <ShieldCheck className="h-5 w-5 text-accent-green" />
          </div>
          <div>
            <h4 className="text-xs font-bold text-slate-200 uppercase tracking-wider">
              Verification Verified successfully
            </h4>
            <p className="text-[10px] text-slate-400 mt-0.5 leading-relaxed">
              Zero hallucinations detected. Citation sources matched. Generation safely published to chat stream.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
