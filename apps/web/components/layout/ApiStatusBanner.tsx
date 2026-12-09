"use client";

import { AlertCircle } from "lucide-react";
import { API_BASE_URL } from "@/lib/api";

export function ApiStatusBanner({ error }: { error: unknown }) {
  if (!error) return null;
  const msg = error instanceof Error ? error.message : "Unable to reach backend API.";
  return (
    <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-xs text-rose-800 flex items-start gap-3">
      <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
      <div className="space-y-1">
        <div className="font-semibold">Backend API Unreachable ({API_BASE_URL})</div>
        <div className="text-rose-700">
          {msg}. Run{" "}
          <code className="px-1.5 py-0.5 rounded bg-rose-100 font-mono">
            .\start-backend.ps1
          </code>{" "}
          from the project root (or{" "}
          <code className="px-1.5 py-0.5 rounded bg-rose-100 font-mono">
            cd backend; .\.venv\Scripts\python.exe -m uvicorn aeroq.main:app --reload --port 8000
          </code>
          ).
        </div>
      </div>
    </div>
  );
}
