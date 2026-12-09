"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  Atom,
  BarChart3,
  BrainCircuit,
  Cpu,
  History,
  Home,
  Info,
  LayoutDashboard,
  Map,
  Menu,
  Plane,
  X,
} from "lucide-react";
import { ReactNode, useState } from "react";

const NAV_ITEMS = [
  { href: "/", label: "Home", icon: Home },
  { href: "/dashboard", label: "Command Center", icon: LayoutDashboard },
  { href: "/simulations", label: "Live Simulation", icon: Map },
  { href: "/scenarios", label: "Scenario Builder", icon: Activity },
  { href: "/drones", label: "Drone Fleet", icon: Plane },
  { href: "/quantum-lab", label: "Quantum Lab", icon: Atom },
  { href: "/ai-lab", label: "AI Health Lab", icon: BrainCircuit },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/history", label: "Simulation History", icon: History },
  { href: "/about", label: "About AeroQ", icon: Info },
];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <div className="min-h-screen flex bg-[#070b14] text-slate-200">
      {/* Mobile overlay */}
      {open && (
        <div
          className="fixed inset-0 bg-black/60 z-40 lg:hidden"
          onClick={() => setOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-50 w-64 bg-[#0b1120] border-r border-slate-800/80 flex flex-col transition-transform duration-200 ${
          open ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        }`}
      >
        <div className="h-16 px-5 flex items-center justify-between border-b border-slate-800/80">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-cyan-500/15 border border-cyan-400/30 flex items-center justify-center text-cyan-400">
              <Cpu className="w-4 h-4" />
            </div>
            <div>
              <div className="font-semibold tracking-wide text-slate-100 leading-none">
                AERO<span className="text-cyan-400">Q</span>
              </div>
              <div className="text-[10px] uppercase tracking-widest text-slate-400 mt-1">
                Quantum-AI SAR
              </div>
            </div>
          </Link>
          <button
            className="lg:hidden text-slate-400 hover:text-white"
            onClick={() => setOpen(false)}
            aria-label="Close sidebar"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  active
                    ? "bg-cyan-500/15 text-cyan-300 border border-cyan-500/30"
                    : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/50 border border-transparent"
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="p-4 border-t border-slate-800/80 text-[11px] text-slate-500 leading-relaxed">
          <div className="font-medium text-slate-400 mb-0.5">Research Simulation</div>
          Simulated UAV telemetry &amp; local Qiskit/PennyLane execution.
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 border-b border-slate-800/80 bg-[#0b1120]/70 backdrop-blur px-4 lg:px-6 flex items-center justify-between sticky top-0 z-30">
          <div className="flex items-center gap-3">
            <button
              className="lg:hidden text-slate-300 hover:text-white"
              onClick={() => setOpen(true)}
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <span className="text-xs font-mono uppercase tracking-wider text-slate-400">
              Autonomous Disaster Search &amp; Rescue Platform
            </span>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              SIMULATION MODE
            </span>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
