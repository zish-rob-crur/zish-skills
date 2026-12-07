# Interaction Examples

All cases below are synthetic calibration scenarios. Apply the workflow to fresh evidence in each session; never cite these examples as facts about the current repository.

## 1. Frame the Problem With Appetite and an Eigenquestion (Turn 1)

**Scenario:** The user opens with "I want to add an approval workflow toggle to our agent runner."

**Response:** Inspect existing runner and permission code (`src/runner/execute.ts`, `src/policy/rules.ts`) first, skip sycophantic praise, and establish appetite, baseline, and the root Eigenquestion before designing toggles:

- Reframe problem and appetite: verify what operator incident triggered the ask, establish how much budget it merits (e.g., 1-week v1 appetite), and note a low-cost baseline (existing per-tool allowlists in `src/policy/rules.ts` already block unapproved external calls without building a queue).
- Lead `docs/thinking/2026-11-17-approval-flow.md` with the root Eigenquestion (`T1`): "Must v1 halt before an action runs, or only audit actions afterward?" Explain that pre-run halting drives `T2` (approver routing and timeouts) and `T3` (entry flow), whereas post-hoc audit eliminates `T2`.
- Show `Decided: none | Current: T1 | Queued: T2, T3` and ask one open question on `T1` without pushing a toggle design.

## 2. Run a Tiger Check, Prune Topics, and Breadboard Next Flow

**Scenario:** On `T1`, the user confirms the 1-week appetite and says "v1 only needs post-hoc audit; operators shouldn't block mid-run."

**Response:** Check the repo (`src/events/audit.ts` already records tool calls) and run a pre-mortem separating real **Tigers / Rabbit Holes** from harmless **Paper Tigers**:

- **Tiger / Rabbit Hole:** External webhooks in `src/tools/notify.ts` cannot be rolled back once sent—if a bad rule fires twice, post-hoc audit spots it after customer impact. Ignore harmless paper tigers such as 50ms async log lag. Ask if webhook allowlists cover this risk for v1.
- **Outcome:** User confirms allowlists guard webhooks and locks `T1` (`Decided`, User). Prune `T2` (`Pruned — post-hoc audit removes approver routing and timeout queue`), sync `docs/thinking/2026-11-17-approval-flow.md`, and open `T3` with a 3-line text **breadboard**: `Runner Config -> Enable audit flag -> Audit Log Page shows tool + caller`.

## 3. Crash the Naive Baseline First, Then Compare Options With Transparent Leaning

**Scenario:** On `T3` (export delivery), `src/exports/api.ts::createExport` cancels work when the HTTP connection drops (`tests/exports/disconnect.test.ts`), and the user asks what options exist while prioritizing reliability over fewer client requests.

**Response:** Expose why the zero-new-plumbing baseline fails first (*Productive Failure*), then assemble options around that critical invariant (`job lifecycle must outlive the HTTP socket`):

- **Naive baseline failure:** Keeping synchronous HTTP streaming alone (`createExport` as-is) aborts the database cursor whenever mobile clients background the tab—violating `survives disconnect`. Any viable design must decouple job execution from the request socket.
- **Persist job + unified status polling.** The job survives a disconnect. The client uses one delivery path and polls for completion.
- **Sync wait + fallback status check.** To survive a disconnect, the job must also keep running after the request ends. The client handles both a direct response and a fallback status check.

- **Agent leaning:** Given your preference for reliability over request count and a single v1 retrieval path, unified polling fits better and avoids maintaining two client read paths. Whether `src/workers/jobs.ts` recovers jobs across worker restarts remains unverified.
- **Record cleanly:** When the user accepts polling, log `Decided` under User with the stated rationale and accepted client polling cost, plus a separate open check on worker restart recovery. Never fold unaccepted caveats into user rationale.

## 4. Revise a Settled Topic Without Losing History

**Scenario:** A benchmark reveals exports run 4 minutes, invalidating an earlier preference for synchronous HTTP responses.

**Response:** Update the active decision to async job polling, record `Sync HTTP -> Persist job + polling; triggered by 4-minute runtime benchmark; user accepts extra poll step` in `Decision Log & Revisions` while keeping the original rationale visible, and re-check downstream error-handling topics that assumed synchronous HTTP status codes.

## 5. Work Without Target Repo Access

**Scenario:** The user asks to structure and think through a product outline when no workspace or repo is attached.

**Response:** Create the portable thinking document locally (or in chat if read-only), mark `Evidence Scope: No repo access — code facts unverified`, track concrete codebase checks under `Open Verifications`, and continue the topic-by-topic loop without inventing file paths or symbol contracts.

## 6. Run a `3m · 6m · 1y` Premortem Before Locking One-Way Agent Architecture

**Scenario:** Across `T1–T3`, the user is about to lock an attachment-analysis design that pre-builds derived vector/SQLite bundles on upload and routes queries through a 4-step planner subagent.

**Response:** Before closing, treat failure as an established fact, ask for the user's gut concern first, and scan `3m · 6m · 1y`:

- **3m (Adoption & dirty reality):** Upload-time pre-indexing blocks large spreadsheets for 20+ seconds before the user asks a question, and scanned PDFs without a text layer fail ingestion silently (`Verify`: test raw on-demand reads on a 15-file benchmark first).
- **6m (Coupling & phase-2 lock-in):** Persisting `derived_bundle_v1` rows in core attachment tables forces schema migrations whenever parser versions change.
- **1y (10x model shift / Bitter Lesson):** If multimodal context and tool speed improve 5–10x, the isolated read-only file sandbox and benchmark suite remain **durable assets**, whereas the upload-time pre-chunker and 4-step planner subagent become **obsolete scaffolding**. Keep raw files as the sole source of truth, skip upload-time derived tables in v1, and record a `Sunset trigger` on any temporary page-slicing helper (`delete once native multimodal page inspection meets <3s p95`).
