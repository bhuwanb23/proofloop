import { HealthBadge } from "@/components/layout/HealthBadge";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center gap-6 px-6 py-16">
      <div className="flex items-center justify-between">
        <span className="text-sm font-semibold uppercase tracking-widest text-primary">
          ProofLoop
        </span>
        <HealthBadge />
      </div>

      <h1 className="text-4xl font-bold leading-tight sm:text-5xl">
        Verify what your agent actually did.
      </h1>

      <p className="max-w-2xl text-lg text-slate-400">
        ProofLoop checks AI claims against Stripe, Git, and policy documents — and
        shows you the gaps before your customers do.
      </p>

      <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-4 text-sm text-slate-400">
        Stage 3.1 foundation is live. Upload, verification, and fix screens land in
        later sprints.
      </div>
    </main>
  );
}
