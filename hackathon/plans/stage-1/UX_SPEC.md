# UX_SPEC.md — ProofLoop v1

**Stage:** 1.4 — UX Design
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen for build). No code yet.

---

## 1. UX Principle

**Design for judges, not engineers.** Every screen must answer, in under 10 seconds:

1. What did the AI claim?
2. What does reality show?
3. What is the gap?
4. What should I fix?
5. Did the fix work?

If a screen does not serve those five questions, it does not ship.

---

## 2. User Flow (primary)

```
Landing / Upload Run
        │  (choose demo dataset or upload trace)
        ▼
Verification Results  ──► Failure Mode View ──► Fix Suggestion View
        │                        │                       │
        │                        └───────────────────────┘
        ▼
Before / After View  (after reverification)
```

Secondary: back-navigation from any detail screen to Results; failure list is sortable by severity.

---

## 3. Global Layout

- Top bar: product name **ProofLoop**, run selector, "Run verification" primary button.
- Left rail (optional): run summary (claims, failures, verified, impact).
- Content area: screen-specific.
- No sidebar analytics, no charts beyond simple counts.

**Design tokens**

| Token | Value |
|---|---|
| Background | `#0B0F14` (dark) / `#FFFFFF` (light) |
| Surface | `#131A22` / `#F7F8FA` |
| Primary | `#4F8CFF` |
| Critical | `#E5484D` |
| High | `#F5A623` |
| Medium | `#F5D90A` |
| Low | `#30A46C` |
| Text | `#E6EDF3` / `#11181C` |
| Radius | 8px |
| Font | Inter / system-ui |

Severity color mapping is consistent everywhere: Critical=red, High=orange, Medium=yellow, Low=green.

---

## 4. Screen 1 — Upload Run

**Goal:** start verification in one click.

```
┌──────────────────────────────────────────────┐
│  ProofLoop                          [Run ▶]  │
├──────────────────────────────────────────────┤
│                                              │
│   Verify what your agent actually did.       │
│                                              │
│   ┌────────────────────────────────────────┐ │
│   │  Drop a trace JSON here, or browse     │ │
│   └────────────────────────────────────────┘ │
│                                              │
│   or  [ Use demo dataset ▾ ]                 │
│        • Refund missing                      │
│        • Policy drift                        │
│        • Notification mismatch               │
│                                              │
│   [ Run verification ]                       │
└──────────────────────────────────────────────┘
```

**Actions:** Upload Trace (drag-drop / browse), Select Demo Dataset, Run Verification.
**States:** idle, file-hover, file-invalid (inline error), submitting (spinner on button), error (toast).
**Copy:** headline "Verify what your agent actually did."; sub "ProofLoop checks AI claims against Stripe, Git, and policy — and shows you the gaps."
**Validation:** trace must be valid JSON with `spans[]`; otherwise inline "This doesn't look like a trace file."

---

## 5. Screen 2 — Verification Results

**Goal:** the hero summary — instant verdict.

```
┌──────────────────────────────────────────────┐
│  Run: Support agent — refund batch    [↻]    │
├──────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │ Claims   │ │ Failures │ │ Verified │      │
│  │    3     │ │    3     │ │    0     │      │
│  └──────────┘ └──────────┘ └──────────┘      │
│                                              │
│  Impact score: 1512        [Before/After →]  │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │ ● Critical  Refund claimed, not issued │ │
│  │   Missing artifact · 1 affected        │ │
│  ├────────────────────────────────────────┤ │
│  │ ● High      Policy v3 used, v4 current │ │
│  │   Policy mismatch · 1 affected         │ │
│  ├────────────────────────────────────────┤ │
│  │ ● High      Notification never sent    │ │
│  │   Missing artifact · 1 affected        │ │
│  └────────────────────────────────────────┘ │
└──────────────────────────────────────────────┘
```

**Shows:** Claims Processed, Failures Found, Verified Claims, Impact Score (hero metrics), ranked failure cards.
**Interactions:** click a failure card → Screen 3; "Before/After →" → Screen 5; "↻" re-runs verification.
**States:** loading (skeleton cards), empty (no failures → green "All claims verified"), error (banner with retry).

---

## 6. Screen 3 — Failure Mode View

**Goal:** deep dive + proof. **Most important page.**

```
┌──────────────────────────────────────────────┐
│  ← Results                                   │
│  Refund claimed, not issued     ● Critical   │
│  Missing Artifact · Severity 504 · 1 affected│
├──────────────────────────────────────────────┤
│  Claim (what the AI said)                    │
│  "I've refunded $50 to customer 123."        │
│  span-17 · confidence 0.94                   │
├──────────────────────────────────────────────┤
│  Reality (what actually happened)            │
│  GET /v1/refunds?customer=123 → data: []     │
│  No refund object found.                     │
├──────────────────────────────────────────────┤
│  Gap                                         │
│  Claimed: refund $50 · Actual: none          │
├──────────────────────────────────────────────┤
│  [ View fix suggestion → ]                   │
└──────────────────────────────────────────────┘
```

**Shows:** Failure Name, Occurrences, Severity, Impact, Evidence (claim / reality / gap side-by-side).
**Interactions:** "View fix suggestion →" → Screen 4; copy evidence button.
**States:** loading, not-found (404 screen), partial-evidence (shows `UNKNOWN` reason).

---

## 7. Screen 4 — Fix Suggestion View

**Goal:** instant understanding of the fix.

```
┌──────────────────────────────────────────────┐
│  ← Failure                                   │
│  Suggested fix                               │
├──────────────────────────────────────────────┤
│  Root cause                                  │
│  Refund call failed silently; agent reported │
│  success.                                    │
├──────────────────────────────────────────────┤
│  File        backend/tools/refund.py:42      │
│  ┌────────────────────────────────────────┐ │
│  │ prompt (copy)                          │ │
│  │ "After stripe.Refund.create, assert    │ │
│  │  status == 'succeeded' and log fails." │ │
│  └────────────────────────────────────────┘ │
├──────────────────────────────────────────────┤
│  Patch preview (read-only)                   │
│  + if refund.status != 'succeeded':          │
│  +     raise RuntimeError(...)               │
├──────────────────────────────────────────────┤
│  [ Copy prompt ]   [ Copy patch ]            │
└──────────────────────────────────────────────┘
```

**Shows:** Root Cause, Suggested File, Suggested Prompt, Suggested Patch.
**Interactions:** Copy prompt, Copy patch. **No apply button** (MVP: suggest only).
**States:** no-suggestion (explains why), loading.

---

## 8. Screen 5 — Before/After View

**Goal:** the "wow" moment. **The winning screen.**

```
┌──────────────────────────────────────────────┐
│  Before / After                              │
├──────────────────────────────────────────────┤
│   Before            →            After       │
│     3                           0            │
│   failures                   failures        │
│                                              │
│   ┌──────────────┐        ┌──────────────┐   │
│   │ ███          │        │              │   │
│   │ ███          │        │              │   │
│   └──────────────┘        └──────────────┘   │
│                                              │
│   Improvement: 100%                          │
│                                              │
│   [ Run again ]   [ Back to results ]        │
└──────────────────────────────────────────────┘
```

**Shows:** Failures Before, Failures After, Improvement %.
**Interactions:** Run again, Back to results.
**States:** pre-reverify (prompt "Run reverification to see the delta"), loading, complete.

---

## 9. Component Inventory

| Component | Used on | Notes |
|---|---|---|
| `TopBar` | all | product name, run selector, primary action |
| `MetricCard` | 2 | label + big number |
| `SeverityBadge` | 2,3 | color-coded |
| `FailureCard` | 2 | clickable row |
| `EvidenceBlock` | 3 | claim/reality/gap |
| `CodeBlock` | 4 | prompt/patch, copy button |
| `BeforeAfterChart` | 5 | two bars + delta |
| `EmptyState` | 2,3,4 | friendly message |
| `Toast` | all | errors/copy confirmations |

---

## 10. Interaction & Feedback Rules

- Every async action shows a spinner within 150 ms.
- Copy actions show a toast "Copied".
- Errors are inline where possible; toasts for transient failures.
- Destructive actions: none in MVP.
- Keyboard: `Tab` order follows reading order; `Enter` activates primary button.

---

## 11. Accessibility

- Color is never the only severity signal — badge text always present.
- Contrast ≥ 4.5:1 for text.
- All interactive elements reachable by keyboard and have visible focus rings.
- Evidence blocks use semantic headings (`h2`/`h3`).
- Alt text for any icon-only buttons.

---

## 12. Demo Path (judge-facing, 150 s)

1. Screen 1 — pick demo dataset → Run (10 s).
2. Screen 2 — "3 claims, 3 failures, 0 verified" (20 s).
3. Screen 3 — open Critical failure, show claim vs reality (30 s).
4. Screen 4 — show suggested fix + copy prompt (30 s).
5. Screen 5 — reverify → 3 → 0, 100% improvement (40 s).
6. Close: "Observability records what the AI said. We check whether reality agrees." (20 s).

---

## 13. UX Exit Checklist

- [x] 5 screens defined with wireframes
- [x] Actions + states per screen
- [x] Copy + validation defined
- [x] Component inventory
- [x] Accessibility rules
- [x] Demo path locked
