import Link from "next/link";
import { ArrowRight, Atom, BrainCircuit, Compass, ShieldAlert } from "lucide-react";

const CAPABILITIES = [
  {
    icon: Atom,
    title: "Qiskit QAOA Mission Optimization",
    desc: "Formulates UAV-to-target assignment as a constrained QUBO solved via QAOA on Qiskit StatevectorSampler & AerSimulator, benchmarked against exact enumeration, greedy, and simulated annealing.",
  },
  {
    icon: BrainCircuit,
    title: "Hybrid Quantum-Classical AI",
    desc: "Predicts Normal, Degraded, and Critical UAV health from multivariate telemetry sequences using a PyTorch GRU coupled with a 4-qubit PennyLane Variational Quantum Circuit.",
  },
  {
    icon: Compass,
    title: "Risk-Aware A* Route Planning",
    desc: "Computes obstacle-avoiding, no-fly-zone-compliant, hazard-weighted geographical paths with battery reserve verification.",
  },
  {
    icon: ShieldAlert,
    title: "Dynamic Mission Replanning",
    desc: "Detects simulated motor/RF faults via the hybrid AI model, recalls degraded UAVs to base, and automatically re-optimizes remaining swarm assignments.",
  },
];

export default function LandingPage() {
  return (
    <div className="space-y-10 py-4">
      <section className="rounded-2xl border border-slate-800 bg-gradient-to-b from-[#0f172a] to-[#070b14] p-8 lg:p-12">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/25 text-cyan-300 text-xs font-mono mb-5">
          QUANTUM-AI AUTONOMOUS UAV SWARM
        </div>
        <h1 className="text-3xl lg:text-5xl font-bold tracking-tight text-white max-w-3xl">
          AeroQ: Quantum-AI Search &amp; Rescue Command Platform
        </h1>
        <p className="mt-4 text-slate-300 max-w-2xl text-base lg:text-lg leading-relaxed">
          A research-oriented disaster response simulator uniting Qiskit QAOA mission
          assignment, PennyLane + PyTorch hybrid quantum deep learning, and risk-aware A*
          pathfinding for resilient autonomous UAV coordination.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm transition-colors"
          >
            Open Command Center
            <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            href="/simulations"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg border border-slate-700 hover:border-slate-500 bg-slate-900/80 text-slate-100 font-medium text-sm transition-colors"
          >
            Launch Live Simulation
          </Link>
          <Link
            href="/quantum-lab"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg border border-slate-700 hover:border-slate-500 bg-slate-900/80 text-slate-100 font-medium text-sm transition-colors"
          >
            Quantum Laboratory
          </Link>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {CAPABILITIES.map((c) => {
          const Icon = c.icon;
          return (
            <div
              key={c.title}
              className="rounded-xl border border-slate-800 bg-[#0b1120] p-6 space-y-2.5"
            >
              <div className="w-9 h-9 rounded-lg bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-400">
                <Icon className="w-5 h-5" />
              </div>
              <h2 className="text-lg font-semibold text-slate-100">{c.title}</h2>
              <p className="text-sm text-slate-400 leading-relaxed">{c.desc}</p>
            </div>
          );
        })}
      </section>

      <section className="rounded-xl border border-slate-800 bg-[#0b1120] p-6">
        <h2 className="text-sm font-mono uppercase tracking-wider text-slate-400 mb-3">
          Technology Stack &amp; Scope Notice
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div>
            <div className="text-slate-400 text-xs">Frontend</div>
            <div className="text-slate-100 font-medium">Next.js, React Leaflet, Recharts</div>
          </div>
          <div>
            <div className="text-slate-400 text-xs">Backend</div>
            <div className="text-slate-100 font-medium">FastAPI, SQLAlchemy, PostgreSQL</div>
          </div>
          <div>
            <div className="text-slate-400 text-xs">Quantum</div>
            <div className="text-slate-100 font-medium">Qiskit, Qiskit Aer, PennyLane</div>
          </div>
          <div>
            <div className="text-slate-400 text-xs">AI / ML</div>
            <div className="text-slate-100 font-medium">PyTorch GRU + PennyLane VQC</div>
          </div>
        </div>
        <p className="mt-4 text-xs text-slate-500">
          AeroQ is a software simulation prototype. All UAV telemetry, fault events, and
          quantum circuit executions run on local simulators and do not control physical
          aircraft.
        </p>
      </section>
    </div>
  );
}
