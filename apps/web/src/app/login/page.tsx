"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { apiRequest, setStoredToken } from "@/lib/api";

interface LoginResponse {
  tokens: { access_token: string };
}

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("ops-admin@supplyshield.example.com");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const data = await apiRequest<LoginResponse>("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setStoredToken(data.tokens.access_token);
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to sign in.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <div className="mx-auto mt-10 max-w-md rounded-xl border border-slate-800 bg-[#111a2c] p-6">
        <h1 className="text-lg font-semibold text-white">Sign in to SupplyShield AI</h1>
        <p className="mt-1 text-xs text-slate-400">
          Connects to FastAPI (`POST /api/v1/auth/login`) with Argon2id + JWT RBAC
        </p>

        <form onSubmit={handleSubmit} className="mt-5 flex flex-col gap-3.5">
          <label className="flex flex-col gap-1 text-xs text-slate-300">
            Email
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="rounded-lg border border-slate-700 bg-[#0d1626] px-3 py-2 text-sm text-white outline-none focus:border-emerald-500"
            />
          </label>
          <label className="flex flex-col gap-1 text-xs text-slate-300">
            Password
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              className="rounded-lg border border-slate-700 bg-[#0d1626] px-3 py-2 text-sm text-white outline-none focus:border-emerald-500"
            />
          </label>

          {error ? (
            <div className="rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-2 text-xs text-red-300">
              {error}
            </div>
          ) : null}

          <button
            type="submit"
            disabled={loading}
            className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-emerald-500 disabled:opacity-60"
          >
            {loading ? "Signing in..." : "Sign In"}
          </button>

          <button
            type="button"
            onClick={() => router.push("/")}
            className="rounded-lg border border-slate-700 px-4 py-2 text-xs font-medium text-slate-300 transition hover:bg-slate-800"
          >
            Continue in Demo Mode (No Backend Required)
          </button>
        </form>
      </div>
    </AppShell>
  );
}
