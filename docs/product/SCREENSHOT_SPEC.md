# Screenshot Pack — Stage 9.2 (Curated Visual Story)

## Philosophy

Screenshots are marketing, judge, README, and Devpost assets. Five screenshots
tell the entire story without requiring the demo video. A judge scrolling
through them should understand:

```
Problem
   ↓
Evidence
   ↓
Cause
   ↓
Fix
   ↓
Impact
```

without reading any text.

## The Five Screenshots

| # | Filename | Screen | Purpose |
|---|---|---|---|
| 1 | `01-dashboard-hero.png` | Dashboard | Hero / thumbnail — something is seriously wrong |
| 2 | `02-evidence-view.png` | Evidence Viewer | Trust — ProofLoop isn't guessing |
| 3 | `03-root-cause.png` | Root Cause / Failure Explorer | Intelligence — understanding, not just detection |
| 4 | `04-fix-panel.png` | Fix Panel | Actionability — tells you what to do |
| 5 | `05-before-after.png` | Before/After | Magic shot — the value |

## Screenshot Details

### 1. Dashboard (Hero)
Capture: 🚨 Policy Drift, 386 Customers Affected, Critical, 98% Confidence.
Visible cards: Affected Customers 386, Critical Clusters 1, Recommended Action:
Update Policy Loader. This is the thumbnail used everywhere.

### 2. Evidence Viewer (Trust)
Capture: Claim "Refund approved using Policy v3", Reality "Policy v4 Active",
Diff v3 → v4. Evidence Confidence 98%. Judge reaction: "I see exactly why this
failed."

### 3. Root Cause (Intelligence)
Capture: Policy Drift, Affected 386 Customers, Root Cause "refund-service still
references policy_v3.md", Confidence 98%. Judge reaction: "It found the cause."

### 4. Fix Panel (Actionability)
Capture: Recommended Fix "Update policy loading logic", Location
`services/policy_loader.py`, "Copy Prompt For Claude Code", patch preview
`- load("policy_v3.md")` / `+ load_active_policy()`. Judge reaction: "It tells me
what to do."

### 5. Before/After (Magic Shot)
Capture: Large centered 386 → 16, 95.8% Improvement, 370 Customer Failures
Prevented. Possibly the strongest screenshot.

## Ordering

Always: Dashboard → Evidence → Root Cause → Fix → Before/After. This forms a
complete visual story.

## Devpost Gallery Layout

Image 1 Dashboard, Image 2 Evidence, Image 3 Root Cause, Image 4 Fix, Image 5
Impact. A judge skimming the gallery should understand the product.

## Quality Rules

Use: 1920×1080, consistent theme, same dataset, same scenario, large readable
text, no debug elements, no browser bookmarks, no local URLs.

Avoid: tiny fonts, JSON dumps, terminal windows, architecture diagrams,
developer tools, empty states.

## Files

Located in `demo/screenshots/`:
- `01-dashboard-hero.png`
- `02-evidence-view.png`
- `03-root-cause.png`
- `04-fix-panel.png`
- `05-before-after.png`
