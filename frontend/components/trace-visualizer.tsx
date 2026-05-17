"use client";

import { Activity, Clock, Cpu, CheckCircle2, XCircle, AlertCircle, ChevronDown, ChevronRight } from "lucide-react";
import { useState } from "react";

export interface TraceNode {
  node: string;
  latency_ms: number;
  metadata?: {
    rewritten_query?: string;
    subqueries_count?: number;
    documents_retrieved?: number;
    is_mock_injected?: boolean;
    citations_extracted?: number;
    generation_length?: number;
    confidence_score?: number;
    hallucination_score?: number;
    feedback?: string;
    failure_reasons?: string[];
    new_retry_count?: number;
    groundedness_score?: number;
  };
}

interface TraceVisualizerProps {
  traces: TraceNode[];
}

export default function TraceVisualizer({ traces }: TraceVisualizerProps) {
  const [collapsedNodes, setCollapsedNodes] = useState<Record<string, boolean>>({});

  const toggleNode = (nodeName: string) => {
    setCollapsedNodes((prev) => ({ ...prev, [nodeName]: !prev[nodeName] }));
  };

  const getNodeIcon = (node: string, metadata: any) => {
    if (node === "critic") {
      const score = metadata?.confidence_score ?? 1.0;
      return score < 0.7 
        ? <AlertCircle className="h-4.5 w-4.5 text-accent-orange shrink-0" />
        : <CheckCircle2 className="h-4.5 w-4.5 text-accent-green shrink-0" />;
    }
    if (node === "reflection") {
      return <AlertCircle className="h-4.5 w-4.5 text-accent-orange shrink-0 animate-pulse" />;
    }
    if (node === "final_response") {
      const isRefusal = metadata?.is_refusal ?? false;
      return isRefusal
        ? <XCircle className="h-4.5 w-4.5 text-accent-red shrink-0" />
        : <CheckCircle2 className="h-4.5 w-4.5 text-accent-green shrink-0" />;
    }
    return <CheckCircle2 className="h-4.5 w-4.5 text-[#00f2fe] shrink-0" />;
  };

  const getFriendlyNodeName = (node: string) => {
    return node
      .split("_")
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(" ");
  };

  const getNodeSubtext = (node: string, metadata: any) => {
    if (!metadata) return "";
    switch (node) {
      case "query_rewriter":
        return `Expanded to ${metadata.subqueries_count ?? 1} subqueries`;
      case "retrieval":
        return `Fetched ${metadata.documents_retrieved ?? 0} docs from Qdrant`;
      case "generator":
        return `Created ${metadata.citations_extracted ?? 0} cited claims`;
      case "critic":
        return `Conf: ${((metadata.confidence_score ?? 1) * 100).toFixed(0)}% | Hallucination: ${((metadata.hallucination_score ?? 0) * 100).toFixed(0)}%`;
      case "reflection":
        return `Identified: ${metadata.failure_reasons?.join(", ") || "suboptimal bounds"}`;
      default:
        return "Step executed successfully";
    }
  };

  if (!traces || traces.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center p-8 border border-slate-900 bg-slate-950/20 rounded-2xl text-center space-y-3">
        <Activity className="h-8 w-8 text-slate-700 animate-pulse" />
        <p className="text-slate-500 text-xs font-medium">
          Awaiting query execution to stream system node traces...
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between border-b border-slate-900 pb-3">
        <div className="flex items-center gap-2">
          <Clock className="h-4.5 w-4.5 text-[#00f2fe]" />
          <h3 className="font-bold text-sm font-outfit uppercase tracking-wider text-white">
            Distributed Execution Trace Tree
          </h3>
        </div>
        <span className="text-[10px] uppercase font-bold tracking-wider px-2.5 py-1 bg-slate-900 border border-slate-800 text-slate-400 rounded-lg">
          LangSmith API Protocol
        </span>
      </div>

      <div className="space-y-2 max-h-[450px] overflow-y-auto pr-1">
        {traces.map((trace, idx) => {
          const isCollapsed = collapsedNodes[trace.node + idx];
          const hasMetadata = !!trace.metadata;
          const isReflection = trace.node === "reflection";
          
          return (
            <div 
              key={trace.node + idx}
              className={`p-3.5 rounded-xl border transition-all duration-300 ${
                isReflection 
                  ? "bg-accent-orange/5 border-accent-orange/20" 
                  : "bg-slate-950/40 border-slate-900 hover:border-slate-800"
              }`}
            >
              <div className="flex items-center justify-between gap-4">
                <div 
                  className="flex items-center gap-2.5 cursor-pointer select-none min-w-0"
                  onClick={() => hasMetadata && toggleNode(trace.node + idx)}
                >
                  {hasMetadata ? (
                    isCollapsed ? <ChevronRight className="h-4 w-4 text-slate-500 shrink-0" /> : <ChevronDown className="h-4 w-4 text-slate-500 shrink-0" />
                  ) : (
                    <div className="w-4" />
                  )}
                  {getNodeIcon(trace.node, trace.metadata)}
                  <div className="min-w-0">
                    <span className="text-xs font-bold text-slate-100 truncate block">
                      {getFriendlyNodeName(trace.node)}
                    </span>
                    <span className="text-[10px] text-slate-500 font-semibold truncate block mt-0.5">
                      {getNodeSubtext(trace.node, trace.metadata)}
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-3 shrink-0">
                  <div className="flex items-center gap-1 text-[10px] font-bold text-[#00f2fe] bg-[#00f2fe]/5 px-2 py-1 rounded-md border border-[#00f2fe]/10">
                    <Clock className="h-3 w-3" />
                    {trace.latency_ms.toFixed(0)}ms
                  </div>
                </div>
              </div>

              {/* Collapsible Metadata Drawer */}
              {hasMetadata && !isCollapsed && (
                <div className="mt-3.5 pt-3.5 border-t border-slate-900/60 pl-6 space-y-2.5 text-[10px] font-mono text-slate-400">
                  {trace.node === "query_rewriter" && (
                    <>
                      <div>
                        <span className="text-[#00f2fe] font-semibold">Rewritten Query:</span>
                        <div className="mt-1 p-2 rounded bg-slate-900/60 text-slate-300 leading-relaxed">
                          {trace.metadata?.rewritten_query}
                        </div>
                      </div>
                    </>
                  )}
                  
                  {trace.node === "critic" && (
                    <div className="grid grid-cols-2 gap-2">
                      <div className="p-2 rounded bg-slate-900/60">
                        <span className="text-[#00f2fe] font-semibold">Groundedness:</span>
                        <div className="text-xs font-bold mt-1 text-slate-200">
                          {((trace.metadata?.groundedness_score ?? 0) * 100).toFixed(0)}%
                        </div>
                      </div>
                      <div className="p-2 rounded bg-slate-900/60">
                        <span className="text-accent-red font-semibold">Hallucination:</span>
                        <div className="text-xs font-bold mt-1 text-slate-200">
                          {((trace.metadata?.hallucination_score ?? 0) * 100).toFixed(0)}%
                        </div>
                      </div>
                      <div className="col-span-2 p-2 rounded bg-slate-900/60">
                        <span className="text-accent-orange font-semibold">Critic Evaluation Feedback:</span>
                        <div className="mt-1 font-sans text-slate-300 leading-relaxed">
                          {trace.metadata?.feedback}
                        </div>
                      </div>
                    </div>
                  )}

                  {trace.node === "reflection" && (
                    <div className="col-span-2 p-2 rounded bg-slate-900/60">
                      <span className="text-accent-orange font-semibold">Root Cause Correction Advice:</span>
                      <div className="mt-1 font-sans text-slate-300 leading-relaxed">
                        {trace.metadata?.feedback}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
