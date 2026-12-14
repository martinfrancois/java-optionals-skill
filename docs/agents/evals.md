# Eval Guidance

## Scope

Use this when editing `evals/`, `evals-reference/`, `evals-regression/`, skill evals,
benchmark claims, or scoring rules.

## Rules

- Don't cheat. Don't leak the diagnosis or desired fix in eval prompts.
- Run quality review first, and if it is below 100%, stop and fix all quality issues before any new
  hosted eval rerun. Then execute targeted evals for every changed scenario, and only progressively
  broaden suites after targeted runs are clean. Preserve the daily budget by stopping at each stage
  unless failures require another targeted rerun; only then proceed to broader hosted checks. If a
  broad run shows any with-context below 100%, stop that run and return to targeted reruns for failed
  scenarios only.
- Keep natural activation prompts neutral. Avoid clue words that tell the model the exact failure,
  such as "order-independent" or "preserving laziness", unless those words are truly part of the
  user task. Explicit invocation prompts may name `$java-optionals`, but they should not leak the
  diagnosis or desired fix beyond invoking the skill.
- The Java Optional skill is broadly about Optional correctness, readability, fallback timing,
  boundary handling, stream interop, primitive Optional usage, and avoiding cleanup changes that
  replace one antipattern with another.
- The main eval set is evidence-weighted: it should cover core skill capabilities and give more
  weight to scenario families where hosted runs show the largest improvement with the skill versus
  without it. Read the main score as "where this skill measurably helps most," not as an evenly
  sampled survey of every Optional API.
- The main eval should mirror the real failure mode: tasks where an agent writes or changes Java
  Optional code and may introduce Optional antipatterns.
- The main suite should include at least one scenario for each core capability area that the skill
  claims to improve when a useful with-vs-without delta exists, higher weights for scenario families
  with the largest missed-point reduction, natural and explicit invocation scenarios reported
  separately, and reference scenarios kept separate unless promoted and normalized.
- When choosing or weighting main scenarios, prefer hosted eval evidence: baseline score,
  with-context score, raw score lift, missed-point reduction, and whether failures match real
  observed Optional mistakes.
- Do not promote a reference scenario into main only for topical balance if the baseline already
  solves it and the skill adds little measurable value. Keep low-delta diagnostic cases in
  `evals-reference/`; move repeatedly solved cases to `evals-regression/` only when hosted history
  shows both with-context and without-context are consistently 100%.
- Keep a documented mix of invocation styles. A prompt is natural unless the source issue shows
  the maintainer named the skill. The main set needs at least one natural scenario; `evals/` and
  `evals-reference/` together need both styles (the validator checks both rules):
  - Natural activation scenarios don't mention `$java-optionals`, "use the skill", or similar
    command-style phrasing.
  - Explicit invocation scenarios may say `Use $java-optionals`. On the current default solver an
    explicit prompt primes the Optional shapes the skill teaches, so explicit scenarios rarely
    show lift; keep them as coverage, not as main candidates, until one clears the floor.
  - Report natural, explicit, main eval combined, reference, and regression results separately when
    hosted data is available.
- Include evals where the agent writes new Optional code, not only reviews or refactors snippets.
- Review-only or no-op evals must still require a concrete artifact, such as `review.md`, so empty
  answers can't pass by accident.
- Skill-context-dependent evals require information that only comes from the skill package or agent
  instructions, such as exact wording, commands, procedures, checklists, headers, or bundled
  reference text. Keep them in `evals-regression/` once with-context is 100%, regardless of the
  without-context score. Do not count them in the main or reference lift score, do not describe them
  as natural activation or independent Java Optional reasoning, and do not call weighted checklist
  items hard gates.
- Keep three eval buckets:
  - `evals/` is the main eval set used for public lift reporting.
  - `evals-reference/` is for candidate, diagnostic, and broad coverage scenarios that may still
    help tune or promote future main evals.
  - `evals-regression/` is for scenarios that hosted history shows are consistently solved by both
    with-context and without-context, plus skill-context-dependent checks that are only fair as
    with-context regression coverage. These protect against regressions but should not be part of
    normal lift discovery runs.
- Every scenario directory must contain `task.md`, `criteria.json`, `criteria-meta.json`, and
  `capability.txt`. `criteria.json` holds only what Tessl's schema knows (`context`, `type`, and
  checklist items with `name`, `description`, `max_score`), so `tessl eval lint` stays clean;
  `criteria-meta.json` holds this repository's `metadata` object and a `categories` map from
  checklist name to category. The validators read the merged view.
- Every `criteria-meta.json` must classify `metadata.invocation` and `metadata.task_type`.
- Use `metadata.evidence_type` when scenario placement needs to be explicit:
  - `ordinary_lift`: an ordinary main or reference scenario where both variants are fair to compare.
    This value is invalid in `evals-regression/`.
  - `solved_regression`: a regression scenario that both variants solve at 100%, shown by hosted
    history or, until the hosted run exists, by the local screen (baseline 98 to 100 in every run;
    the local judge takes a point or two on focus and concision items in otherwise correct runs,
    so 98 counts as solved, and the local skill arm at 98 or more). A scenario whose local skill
    arm dips keeps the type only until the hosted run and is listed in this file as provisional.
  - `skill_context_dependent`: a regression scenario that requires skill-package or agent-instruction
    context, so without-context comparison is not fair.
- Every main eval criterion must classify `category` as `safety`, `optional_quality`, or
  `maintainability`.
- Main eval implementation scenarios need compile/artifact checks and behavior checks as safety
  checks, but the main score should mainly measure Optional-specific quality.
- Treat compile and behavior checks as safety-category checks. They make broken answers visible in
  the score, but this skill's public benchmark should be weighted toward the `optional_quality`
  subtotal because the skill is not primarily trying to improve compilation.
- For main eval scenarios, use roughly `15` safety points, `80` Optional-quality points, and `5`
  maintainability points per 100-point scenario unless a scenario has a documented reason to differ.
- `evals-reference/59-checked-boundary-selection-cleanup` (formerly main `11`) keeps its 60-point
  checklist because checked-boundary scoring is noisier; its category ratio still follows the
  main eval policy. It stays reference: its latest hosted baseline scored 80, a gap under the
  30-point floor.
- A scenario is not main evidence when its starting code, or the behavior its task specifies, and
  its expected answer both appear as a worked example in the runtime references or in `SKILL.md`,
  with the same identifiers or renamed ones: the skill arm reads the answer. Shared Optional API
  names, or a one-line prose description of a general rule, do not count; state that overlap in
  plain words in `metadata.runtime_reference_overlap_rationale` of the scenario's
  `criteria-meta.json`. Such scenarios stay in `evals-reference/` until the skill's example
  moves to another domain:
  `evals-reference/05-use-findany`, `evals-reference/10-first-pass-retry-backoff` (its answer is
  the `SKILL.md` step 2 chain), `evals-reference/12-selector-optional`,
  `evals-reference/13-output-path-side-effect`,
  `evals-reference/19-first-pass-redacted-option`, and
  `evals-reference/35-implement-diagnostics-command`.
- When a rule has only one code shape, any code example of it shows the answer of a main scenario
  that tests the rule, even in another domain, and the overlap rule above may not say whether that
  counts. When it doesn't, measure it: run the scenario with the skill on the code-example text and
  on a prose-only variant, several runs each, and keep the code example only if the scenario scores
  no higher with it. For `51` (#183), eight runs each scored 800 of 800 with the `Duration` example
  (`01a1be5a-5750-77d1-9b6e-e1c2577c2c42`, `01a1be5f-fddd-747f-bcaa-ad68a5e16088`) and 798 of 800
  with prose (`01a1be59-e75f-7312-bb98-7c3a1b1e24bb`, `01a1be5f-f087-720e-a834-84b0dfa6a174`), so
  `SKILL.md` states the constant-selection rule in prose.
- `scripts/validate_eval_criteria.py` checks that rule for `evals/` and `evals-reference/`. It
  removes `import` and `package` lines from the runtime references, the always-on rule in `rules/`,
  and the scenario's `task.md` and shipped `.java` files. Then it counts the code identifiers both
  share, leaving out the names in `JAVA_VOCABULARY_IDENTIFIERS` (Java keywords, JDK and Optional API
  names, and a few generic words such as `message` and `value`), and the 8-word runs of text both
  share. With 4 or more shared identifiers or 3 or more shared runs, a main scenario fails and a
  reference scenario gets a warning; a main scenario with 3 identifiers or 1 to 2 runs gets a
  warning. A recorded `runtime_reference_overlap_rationale` silences both. The identifier count
  can't tell shared domain nouns from a renamed copy, so read the scenario next to the example
  before writing the rationale. Reference stays warning-only because those scenarios don't count
  toward the published lift; the warnings list what needs a rationale or a new example domain before
  a promotion.
  The check doesn't read `SKILL.md`, so compare its examples with each main scenario by hand.
  Regression scenarios may overlap and aren't checked. Neither is a scenario whose text reads as
  needing skill context, which the validator already requires to be `skill_context_dependent`
  and therefore in `evals-regression/`.
- Runtime skill references and the always-on rule must not contain eval inventories, expected
  answers, score rubrics, hosted run IDs, or fixed score claims. The criteria validator scans both
  for answer-key markers.
- Every Java scenario, including temporary candidate scenarios, must state the Java version to
  assume, such as `Assume Java 17.`. Criteria should catch accidental use of APIs newer than that
  baseline.
- If the baseline is too high, first check whether the eval is too generic or too easy before
  changing the skill. The baseline should reveal the real failures from the issue.
- Be careful when tightening prompts or scoring. If a change mainly increases empty-output noise or
  brittle failures instead of measuring the Optional behavior better, revert or redesign it.
- A 2x raw score ratio is useful only when earned by honest, realistic eval design. Don't suppress
  legitimate coverage just to improve lift.
- Track raw score, percentage-point lift, raw score ratio, missed-point reduction, and the
  `optional_quality` subtotal when updating benchmark claims.
- Write each checklist item as a closed list of defects a reader can find in the files. Say what
  earns full marks, list the defects with a fixed deduction each, say that the item never scores
  below 0 when the deductions can add up to more than its weight, and name what costs nothing.
  Unless the task rules one of them out, that list has an added test file, access modifiers,
  comments, an unused import, a private helper and a small record. A judge reads open-ended wording such as "keeps
  the change focused" or "avoids overcomplicated control" differently from one model version to
  the next, and takes a point or two for something the task never forbade.
- Before changing a checklist, replay a hosted run that used the old wording with
  `scripts/replay_hosted.py` and grade each solution twice. A solution that was clean must score
  100 in both gradings, a real defect must cost what it cost before, and the two gradings must
  agree.
- Check the judge before comparing hosted scores across dates. In `tessl eval view --json`, the
  `score` task of each `runMetadata` entry names its model. Tessl's judge was Claude Sonnet 4.6 on
  2026-11-09 and Claude Sonnet 5.5 on 2026-12-14. The same 29 solutions under the same checklists
  scored 100 in 79 of 87 gradings with the first and in 11 of 87 with the second, so a score from
  before the change says nothing about a score after it. `evals-reference/NUMBERING.md` has the
  numbers.
- Every retained scenario's 100% with-context result must come from the current runtime bundle,
  `skills/java-optionals/` plus `rules/`. A commit that touches either one invalidates that
  evidence for every suite, so freeze runtime text before spending hosted budget.
- If with-context is below 100%, keep the scenario in its current suite. Fix the skill or eval in
  place and run that scenario targeted until it is clean before running broader suites. Do not move
  failing with-context scenarios to hide them.
- Promote or demote scenarios based on purpose and evidence:
  - `with-context < 100`: targeted fix/rerun in place.
  - `with-context = 100` and `without-context < 100`: useful lift evidence; keep in main or
    reference depending on coverage and weighting.
  - `with-context = 100` and `without-context = 100` repeatedly: candidate for
    `evals-regression/`.
- A new scenario should not move to main unless its percentage-point delta is at least 30 percentage
  points and it improves capability coverage. Treat 30 pp as maintainer policy for future promotion
  or demotion decisions, not as a current hosted benchmark result. Old hosted deltas are historical
  evidence only; do not use them for release-readiness claims, public score/lift claims, or current
  benchmark claims until they are rerun against the current active suite membership, denominator,
  commit/ref, natural/explicit split, and pinned CLI behavior.
- Don't hide scenarios merely because the baseline solves them. Move them to `evals-regression/`
  only when they're consistently solved by both variants and are better as safety-net coverage than
  lift or diagnostic evidence.
- For transcript-derived cases, compare the reduced scenario against available replay evidence, PR
  notes, or git history before adding main evals. The reduced eval should reproduce the same
  without-skill vs with-skill difference seen in the full repository. If the with-skill replay still
  fails, record it as a regression target instead of promoting it as a passing eval.
- Historical eval inventories, replay plans, hosted-run notes, and legacy eval formats are not kept
  as active documentation. Keep current policy in these docs and use git history for old answer
  keys, replay logs, and one-off run details.
- Keep hosted eval usage minimal while preserving confidence:
  - Use `scripts/run_eval_suite.sh` so variants match suite purpose and runs use the plugin context.
  - Use Tessl's default solver unless the account has model-selection entitlements and you intentionally
    want a representative frontier check. The hosted default is intentionally not pinned by policy.
    See Tessl model-selection notes if available:
    - https://docs.tessl.io/changelog
    - https://tessl.io/blog/why-were-changing-our-default-eval-model/
  - Main and reference scenarios run with both variants.
  - Regression scenarios run with context only by default. Run regression without-context only when
    intentionally checking whether a scenario should move back to reference.
  - For skill or eval changes, first run only the affected scenario directories.
  - If any affected with-context result is below 100%, keep rerunning only those targeted scenarios
    after fixes until they are clean.
  - Then run `evals/` for the main score.
  - Run relevant `evals-reference/` scenarios when deciding promotion or checking nearby behavior.
  - Run `evals-regression/` as a final safety check before release or after broad changes, not on
    every tuning loop.
  - A pure move between `evals/`, `evals-reference/`, and `evals-regression/` does not need a hosted
    rerun when `task.md`, scoring criteria, and `capability.txt` are unchanged except for
    suite-placement metadata or numbering notes.

Current active suite structure:

- `evals/`: 6 scenarios, 600 checklist points, all natural: `37`, `45`, `51`, `55`, `56`, `57`.
  Their latest hosted both-arms run scored 288 without the skill and 600 with it, about 2.08x, on
  2026-11-09; the run ID is in `evals/NUMBERING.md`.
- `evals-reference/`: 42 scenarios, 2744 checklist points, broad candidate and diagnostic coverage,
  with `54` as the explicit-invocation coverage; `13` and `48` sit here because their hosted
  baseline scored 100 although the local screen fails them more often than not.
- `evals-regression/`: 13 scenarios, 786 checklist points, with-context safety coverage.

Main placements rest on hosted runs; reference and regression placements made on 2026-10-21 rest
on the local screen and are provisional until the hosted runs exist; the suite `NUMBERING.md` files hold the per-scenario numbers. Explicit prompts prime
this solver to write the Optional shapes the skill teaches, so the main suite is natural only
until an explicit scenario clears the 30-point floor.

## Local Baseline Screening

Hosted Tessl runs cost credits (20 per scenario with both variants on the free plan), shared with
the other skill repositories. Hosted runs and reviews may go past the plan's 1,000-credit monthly
allowance. `credits.overLimit: true` in `tessl org usage --json` is not a reason to stop, ask, or
switch to the local screen. Only `credits.blocked: true`, or a run that Tessl refuses with "run out
of credits", stops hosted runs and reviews; the local screen is then the fallback. `tessl eval run`
also prints a separate daily run counter, which is not the credit allowance.

Before the first hosted run of a task, ask the user once whether to screen locally first with
DeepSeek Flash or go straight to hosted Tessl runs, unless the user already
said which. Check the exact solver revision before a local run. A newer revision
requires approval for approximate feedback. Keep those results out of placement
decisions. The script checks both model names before invoking the solver.
See [Local screening with DeepSeek](local-screening.md). Record local results
in `NUMBERING.md` with their revision status. Only matching local runs inform
provisional placement. Use hosted scores for release and benchmark claims.

## Checks

Run the shared validation commands in [Workflow](workflow.md). When editing eval criteria, also run
the criteria JSON check listed there.

## References

- [Workflow](workflow.md)
- [Skill Behavior](skill-behavior.md)
- [Local Screening With DeepSeek](local-screening.md)
