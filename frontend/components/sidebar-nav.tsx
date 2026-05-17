"use client";

import { usePathname, useRouter } from "next/navigation";
import { MessageSquare, UploadCloud, BarChart3, Settings, LogOut, Cpu } from "lucide-react";

export default function SidebarNav() {
  const pathname = usePathname();
  const router = useRouter();

  const menuItems = [
    { name: "Chat Command", path: "/dashboard", icon: MessageSquare },
    { name: "File Ingestion", path: "/dashboard/uploads", icon: UploadCloud },
    { name: "Observability", path: "/dashboard/metrics", icon: BarChart3 },
    { name: "Control Configs", path: "/dashboard/admin", icon: Settings },
  ];

  const handleLogout = () => {
    localStorage.removeItem("rag_auth_token");
    localStorage.removeItem("rag_user_role");
    localStorage.removeItem("rag_username");
    router.push("/login");
  };

  const username = typeof window !== "undefined" ? localStorage.getItem("rag_username") || "operator" : "operator";
  const role = typeof window !== "undefined" ? localStorage.getItem("rag_user_role") || "viewer" : "viewer";

  return (
    <aside className="w-64 border-r border-slate-900/80 bg-slate-950/40 flex flex-col justify-between p-6 z-10 shrink-0">
      <div className="space-y-8">
        {/* Brand Title */}
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-center glow-border">
            <Cpu className="h-5 w-5 text-[#00f2fe]" />
          </div>
          <span className="font-semibold tracking-wider font-outfit text-sm uppercase bg-gradient-to-r from-white to-slate-400 bg-clip-text text-transparent">
            Self-Healing RAG
          </span>
        </div>

        {/* Menu Navigation */}
        <nav className="space-y-1">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.path;

            return (
              <button
                key={item.path}
                onClick={() => router.push(item.path)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-xs font-semibold uppercase tracking-wider transition-all duration-300 ${
                  isActive
                    ? "bg-[#00f2fe]/10 text-[#00f2fe] border-l-2 border-[#00f2fe]"
                    : "text-slate-400 hover:text-white hover:bg-slate-900/40"
                }`}
              >
                <Icon className={`h-4.5 w-4.5 ${isActive ? "text-[#00f2fe]" : "text-slate-500"}`} />
                {item.name}
              </button>
            );
          })}
        </nav>
      </div>

      {/* User Session profile and Logout */}
      <div className="space-y-4">
        <div className="p-3.5 rounded-2xl bg-slate-900/60 border border-slate-800/60 flex items-center gap-3">
          <div className="h-8 w-8 rounded-full bg-gradient-to-tr from-[#4facfe] to-[#00f2fe] flex items-center justify-center font-bold text-slate-950 text-xs uppercase shadow-inner">
            {username.substring(0, 2)}
          </div>
          <div className="min-w-0">
            <div className="text-xs font-bold text-slate-200 truncate">{username}</div>
            <div className="text-[10px] uppercase font-semibold text-[#00f2fe]/70">{role}</div>
          </div>
        </div>

        <button
          onClick={handleLogout}
          className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-xs font-bold uppercase tracking-wider text-accent-red/70 hover:text-accent-red hover:bg-accent-red/5 transition duration-300"
        >
          <LogOut className="h-4.5 w-4.5" />
          Logout Terminal
        </button>
      </div>
    </aside>
  );
}
