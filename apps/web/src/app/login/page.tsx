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
      <div className="agri-card mx-auto mt-8 grid max-w-3xl overflow-hidden rounded-2xl shadow-md md:grid-cols-[1.05fr_1fr]">
        <div className="relative hidden min-h-[340px] md:block">
          <img
            src="/images/stage-farm-harvest.jpg"
            alt="Freshly harvested tomatoes sorted into crates"
            className="h-full w-full object-cover"
          />
          <div className="absolute inset-0 flex flex-col justify-end bg-gradient-to-t from-emerald-950/90 via-emerald-950/35 to-transparent p-5 text-white">
            <h2 className="text-base font-bold">Protect Every Harvest</h2>
            <p className="mt-1 text-xs text-emerald-100">
              Monitor cold-chain risk, match cold storage & buyers, and approve rescues with full
              transparency.
            </p>
          </div>
        </div>

        <div className="p-6">
          <h1 className="text-lg font-bold agri-text-primary">Sign in to SupplyShield AI</h1>
          <p className="mt-1 text-xs agri-text-secondary">
            Connects to FastAPI (`POST /api/v1/auth/login`) with Argon2id + JWT RBAC
          </p>

          <form onSubmit={handleSubmit} className="mt-5 flex flex-col gap-3.5">
            <label className="flex flex-col gap-1 text-xs agri-text-secondary">
              Email
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="agri-card-muted rounded-lg px-3 py-2 text-sm agri-text-primary outline-none focus:border-emerald-600"
              />
            </label>
            <label className="flex flex-col gap-1 text-xs agri-text-secondary">
              Password
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter password"
                className="agri-card-muted rounded-lg px-3 py-2 text-sm agri-text-primary outline-none focus:border-emerald-600"
              />
            </label>

            {error ? (
              <div className="rounded-lg border border-red-600/40 bg-red-500/15 px-3 py-2 text-xs text-red-800 dark:text-red-300">
                {error}
              </div>
            ) : null}

            <button
              type="submit"
              disabled={loading}
              className="rounded-lg bg-emerald-700 px-4 py-2 text-sm font-semibold text-white transition hover:bg-emerald-600 disabled:opacity-60"
            >
              {loading ? "Signing in..." : "Sign In"}
            </button>

            <button
              type="button"
              onClick={() => router.push("/")}
              className="agri-card-muted rounded-lg px-4 py-2 text-xs font-medium agri-text-primary transition hover:opacity-85"
            >
              Continue in Demo Mode (No Backend Required)
            </button>
          </form>
        </div>
      </div>
    </AppShell>
  );
}
