export default function AboutPage() {
  return (
    <div className="space-y-6 max-w-3xl">
      <h1 className="text-2xl font-bold text-slate-900">About AeroQ</h1>
      <div className="rounded-xl border border-slate-200 bg-white p-6 space-y-4 text-sm text-slate-700 leading-relaxed shadow-sm">
        <p>
          <strong>AeroQ</strong> is a research-oriented Quantum-AI simulation platform for
          autonomous UAV swarm coordination in dynamic disaster search-and-rescue scenarios.
        </p>
        <h2 className="text-base font-semibold text-slate-900 pt-2">Scientific Honesty &amp; Scope</h2>
        <ul className="list-disc pl-5 space-y-1.5 text-slate-600">
          <li>
            <strong>Quantum Simulation:</strong> All QAOA circuits run on local Qiskit
            StatevectorSampler or Qiskit AerSimulator (with optional depolarizing/readout noise),
            not physical quantum hardware. No quantum advantage is claimed.
          </li>
          <li>
            <strong>Synthetic Telemetry:</strong> The Classical GRU and Hybrid Quantum GRU
            health predictors are trained on deterministic synthetic UAV flight sequences, not
            real-world flight logs.
          </li>
          <li>
            <strong>Simulation Prototype:</strong> AeroQ does not interface with physical flight
            controllers or certified avionics.
          </li>
        </ul>
      </div>
    </div>
  );
}
