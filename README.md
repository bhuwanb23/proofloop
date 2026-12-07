<p align="center">
  <img src="docs/assets/hero.png" alt="ProofLoop — finds AI failures before customers do" width="100%" />
</p>

<h1 align="center">ProofLoop</h1>

<p align="center">
  <b>Reality verification for AI agents.</b><br/>
  Observability records what the AI said. ProofLoop checks whether reality agrees.
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/Python-3.13-0B1220?style=flat-square&amp;logo=python&amp;logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-3A6FF7?style=flat-square&amp;logo=fastapi&amp;logoColor=white" />
  <img alt="Next.js 15" src="https://img.shields.io/badge/Next.js-15-0B1220?style=flat-square&amp;logo=nextdotjs&amp;logoColor=white" />
  <img alt="370 tests passing" src="https://img.shields.io/badge/tests-370%20passing-12A150?style=flat-square" />
  <img alt="Offline first" src="https://img.shields.io/badge/offline-first-3A6FF7?style=flat-square" />
  <img alt="MIT license" src="https://img.shields.io/badge/license-MIT-0B1220?style=flat-square" />
</p>

<p align="center">
  <a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
  <a href="#the-proof">The proof</a> &nbsp;·&nbsp;
  <a href="#the-product">The product</a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="#under-the-hood">Under the hood</a>
</p>

---

ProofLoop is a verification layer for AI agents. It turns free-form agent output into
structured claims, checks those claims against the systems that hold the truth —
**Stripe, Git, and policy documents** — and reports what actually happened.

Every finding ships with evidence, severity, a root cause, a suggested fix, and a
before/after reverification.

> **The gap:** an agent can say “refund complete” while no refund exists.
> Nothing crashes. No alert fires. The customer finds out first.

## Watch the 60-second film

<p align="center">
  <img src="docs/assets/film.gif" alt="ProofLoop 60-second launch film, playing inline" width="560" />
</p>

<p align="center"><sub>The full film, playing inline. <a href="demo/video/proofloop-launch-v3-60s.mp4">Open the MP4 for full quality and sound →</a></sub></p>

## How it works

<p align="center">
  <img src="docs/assets/diagrams/pipeline.png" alt="The ProofLoop verification pipeline" width="100%" />
</p>

### 01 · Extract the claim
ProofLoop reads the trace, finds the assertions the agent actually made, and
normalizes them into structured claims: action, entities, amount, customer,
policy version. No LLM is involved in extraction.

### 02 · Check reality
Read-only connectors fetch the artifact from Stripe, Git, or the policy store.
A deterministic rules engine compares the claim to the artifact and returns
**VERIFIED**, **FAILED**, **PARTIAL**, or **STALE** — with the evidence attached.

### 03 · Prove the fix
Failures are classified, clustered, and scored. ProofLoop identifies the root
cause, proposes a reviewable patch, then re-runs the same check and shows the
before/after delta. A fix is not accepted because it was suggested; it is accepted
because reality agrees.

<p align="center">
  <img src="docs/assets/diagrams/claim-lifecycle.png" alt="Anatomy of a verified claim" width="100%" />
</p>

## The proof

<p align="center">
  <img src="docs/assets/diagrams/impact.png" alt="Policy Drift reverified: 386 affected customers reduced to 16" width="100%" />
</p>

<h3 align="center">386 → 16 &nbsp;·&nbsp; 95.8% &nbsp;·&nbsp; 370 &nbsp;·&nbsp; 0</h3>
<p align="center"><sub>customers affected &nbsp;·&nbsp; improvement &nbsp;·&nbsp; failures prevented &nbsp;·&nbsp; regressions</sub></p>

The flagship failure: a support agent kept applying **Policy v3** while **Policy v4**
was active. Nothing crashed. 386 customers were affected. ProofLoop found the stale
reference, named the root cause, recommended the policy-loader fix, and reverified
the result: **386 → 16**, a **95.8%** reduction, with no new failures introduced.

## The product

<p align="center">
  <img src="docs/assets/screenshots/dashboard.png" alt="ProofLoop dashboard" width="100%" />
</p>

<p align="center"><sub><b>Dashboard</b> — affected customers, critical clusters, verification coverage, and detection confidence in one surface.</sub></p>

<table>
  <tr>
    <td width="50%">
      <img src="docs/assets/screenshots/evidence.png" alt="Evidence view comparing the claim with the artifact" />
    </td>
    <td width="50%">
      <img src="docs/assets/screenshots/root-cause.png" alt="Root cause view with confidence and investigation trail" />
    </td>
  </tr>
  <tr>
    <td align="center"><sub><b>Evidence</b> — the claim and the artifact side by side, with the contradiction in the middle.</sub></td>
    <td align="center"><sub><b>Root cause</b> — the stale policy reference, with confidence and the investigation trail.</sub></td>
  </tr>
</table>

<p align="center">
  <img src="docs/assets/screenshots/fix-panel.png" alt="ProofLoop fix panel with a reviewable patch" width="100%" />
</p>

<p align="center"><sub><b>Fix</b> — a reviewable patch, implementation risk, blast radius, and the verification steps that must pass before the fix is accepted.</sub></p>

## Every failure has a name

<p align="center">
  <img src="docs/assets/diagrams/taxonomy.png" alt="ProofLoop failure taxonomy" width="100%" />
</p>

Six failure classes. Five verdicts. One deterministic decision.
`MissingArtifact` · `WrongArtifact` · `PartialCompletion` · `PolicyMismatch` ·
`StateDrift` · `StaleArtifact` — every failure lands in one of them, and every
verdict is backed by an artifact.

## Three failures, three fixes

| Scenario | Before | After | Improvement |
|---|---:|---:|---:|
| Refund Missing | 87 | 2 | 97.7% |
| Policy Drift | 386 | 16 | 95.8% |
| Email Mismatch | 52 | 5 | 90.4% |
| **Total** | **525** | **23** | **95.6%** |

Every scenario runs offline from local fixtures: three agent traces, three
artifacts, three policy versions, and expected outcomes.

## Quick start

**Prerequisites:** Python 3.13+, Node 20+, optional Docker.

### Run locally

```bash
git clone https://github.com/bhuwanb23/proofloop.git
cd proofloop

pip install -r backend/requirements.txt
cd frontend && npm install && cd ..

uvicorn backend.main:app --reload --port 8000
# in a second terminal
cd frontend && npm run dev
```

Open **http://localhost:3000** · API docs at **http://localhost:8000/docs**.

### One command

```bash
docker compose up --build
```

No Stripe key, no LLM key, no network. The demo dataset loads automatically and
all three scenarios run from local fixtures. To verify live systems instead, set
`STRIPE_API_KEY`, `GIT_REPO_PATH`, and `POLICY_PATH` — the connectors are read-only.

## Under the hood

<p align="center">
  <img src="docs/assets/diagrams/architecture.png" alt="ProofLoop architecture" width="100%" />
</p>

A FastAPI verification core, three read-only connectors, a Next.js console, and
SQLite. The pass/fail decision is deterministic: rules first, evidence attached,
and an LLM may summarize but never override a verdict. 370 tests, ruff, and a
production build keep it honest.

## Built with

<p align="center">
  <code>Python</code> <code>FastAPI</code> <code>Pydantic</code> <code>Next.js</code> <code>React</code>
  <code>TypeScript</code> <code>Tailwind CSS</code> <code>SQLite</code> <code>Docker</code>
  <code>GitHub Actions</code> <code>Pytest</code> <code>Ruff</code> <code>Stripe API</code>
  <code>Git</code> <code>LLM (optional)</code>
</p>

## Documentation

- [Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [API reference](docs/api/README.md)
- [Demo script](docs/product/DEMO_SCRIPT_SPEC.md)
- [Judge playbook](docs/product/JUDGE_PLAYBOOK.md)
- [Brand system](brand/README.md)

## License

MIT — see [LICENSE](LICENSE).

<p align="center"><sub>ProofLoop · Reality gets the final vote.</sub></p>