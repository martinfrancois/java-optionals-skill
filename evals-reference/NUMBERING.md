# Scenario Numbering

Reference scenarios keep historical numbers from earlier suites. Gaps are intentional when a case
was removed, renamed, promoted to main eval coverage, moved between main eval and reference
coverage, or moved to `evals-regression/` after repeated both-variant 100% results.

Numbers `51` to `58` were added on 2026-10-20 from the open eval issues (one scenario per issue;
the issue link is in each `criteria-meta.json`; `51` to `56` take their code from draft PR #75).
`59` is the former main scenario `11-checked-boundary-selection-cleanup`, renumbered because
`11-lazy-cache-writing` already held that number here.

## Rebuild for the deepseek-v4.1-flash solver (2026-10-21)

Every scenario went through the local screen in `docs/agents/local-screening.md` (DeepSeek V4.1
Flash as the solver, a Claude Haiku judge against each `criteria.json`; percentages, mean over the
runs, range in brackets). Not hosted evidence. Prompts were made natural first: 48 scenarios had
opened with "Use `$java-optionals` to ...", and none of their sources shows the maintainer naming
the skill, so only `54` (issue #70, where he did) stays explicit.

The placement rule: a baseline of 98 to 100 in every run with the skill arm at 98 or more is
regression; a baseline at least 30 points under 100 with the skill arm at 100 is a main
candidate; everything else is reference. The skill arm column names the skill text it was
measured against: `skill-v0` is the 1.0.1 text, `skill-v1` adds the rules from issues #67 to #77,
`skill-v2` the side-effect and helper-parameter rules.

| Scenario | Baseline runs | Without skill | With skill (runs, text) | Suite |
| --- | --- | --- | --- | --- |
| `01-display-name` | 2 | 88 | 100 (2, skill-v0) | reference |
| `02-lazy-upsert` | 2 | 98 (95 to 100) | 100 (2, skill-v0) | reference |
| `03-real-collection-stream` | 2 | 77 (75 to 79) | 100 (2, skill-v0) | reference |
| `04-frontmatter-port-feature` | 2 | 100 | 100 (2, skill-v0) | regression |
| `04-keep-findfirst` | 2 | 80 (73 to 86) | 100 (2, skill-v0) | reference |
| `05-use-findany` | 2 | 97 (94 to 100) | 100 (2, skill-v0) | reference |
| `06-checked-io-boundary` | 2 | 100 | 100 (2, skill-v0) | regression |
| `07-absence-as-error` | 2 | 75 (70 to 80) | 100 (2, skill-v0) | reference |
| `08-nullable-interop` | 2 | 73 (58 to 88) | 100 (2, skill-v1) | reference |
| `09-repeated-reads` | 2 | 96 (92 to 100) | 100 (2, skill-v0) | reference |
| `10-fake-optional-list` | 2 | 98 (95 to 100) | 100 (2, skill-v0) | reference |
| `10-first-pass-retry-backoff` | 2 | 32 (30 to 34) | 100 (99 to 100) (2, skill-v0) | evals |
| `11-lazy-cache-writing` | 2 | 95 (90 to 100) | 100 (2, skill-v0) | reference |
| `12-selector-optional` | 2 | 93 | 100 (2, skill-v0) | reference |
| `13-output-path-side-effect` | 2 | 42 | 100 (2, skill-v0) | reference |
| `14-review-null-workaround` | 2 | 94 (91 to 97) | 98 (97 to 100) (2, skill-v0) | reference |
| `15-review-loop-overcorrection` | 2 | 72 (43 to 100) | 98 (97 to 100) (2, skill-v0) | reference |
| `16-review-checked-helper` | 2 | 81 (70 to 92) | 99 (98 to 100) (2, skill-v0) | reference |
| `17-first-pass-optional-formatting` | 2 | 96 (91 to 100) | 97 (2, skill-v0) | reference |
| `18-first-pass-selector-writing` | 2 | 89 (88 to 90) | 100 (2, skill-v1) | reference |
| `19-first-pass-redacted-option` | 2 | 58 (55 to 60) | 100 (2, skill-v0) | evals |
| `20-review-legacy-null-boundary` | 2 | 75 | 100 (2, skill-v1) | reference |
| `21-review-optional-dto-overreach` | 2 | 78 (75 to 80) | 100 (2, skill-v1) | reference |
| `22-review-findany-order-regression` | 2 | 100 | 100 (2, skill-v1) | regression |
| `23-first-pass-output-routing` | 2 | 64 (28 to 100) | 100 (2, skill-v0) | reference |
| `24-first-pass-priority-fallback` | 2 | 100 | 100 (2, skill-v0) | regression |
| `25-review-single-optional-stream-loop` | 2 | 94 (92 to 95) | 100 (2, skill-v0) | reference |
| `26-review-eager-fallback-regression` | 2 | 100 | 100 (2, skill-v0) | regression |
| `27-review-null-error-workaround` | 2 | 92 (90 to 95) | 100 (2, skill-v0) | reference |
| `28-first-pass-card-move-plan` | 2 | 78 (75 to 80) | 100 (2, skill-v0) | reference |
| `30-first-pass-clean-label` | 2 | 100 | 100 (2, skill-v0) | regression |
| `31-review-repeated-get-cleanup` | 2 | 99 (98 to 100) | 100 (2, skill-v0) | regression |
| `32-implement-workpad-upsert` | 2 | 79 (58 to 100) | 100 (2, skill-v0) | reference |
| `33-implement-command-sanitizer` | 2 | 54 (40 to 69) | 100 (2, skill-v1) | reference |
| `34-implement-workspace-resolution` | 2 | 94 (91 to 98) | 99 (98 to 100) (2, skill-v0) | reference |
| `35-implement-diagnostics-command` | 2 | 60 (60 to 61) | 100 (2, skill-v0) | evals |
| `36-implement-card-move-if-configured` | 2 | 85 (70 to 100) | 100 (2, skill-v0) | reference |
| `37-implement-frontmatter-port` | 2 | 69 | 100 (2, skill-v0) | evals |
| `38-implement-setup-options` | 2 | 100 (99 to 100) | 100 (2, skill-v0) | regression |
| `39-diagnostics-feature-cleanup` | 2 | 56 (54 to 58) | 99 (98 to 100) (2, skill-v0) | reference |
| `40-card-move-feature` | 2 | 80 | 100 (2, skill-v0) | reference |
| `41-setup-defaults-feature` | 2 | 88 (82 to 94) | 98 (97 to 100) (2, skill-v0) | reference |
| `42-primitive-optional-side-effect` | 2 | 94 (92 to 97) | 100 (2, skill-v0) | reference |
| `43-tri-state-optional-boolean` | 2 | 86 (83 to 89) | 100 (2, skill-v0) | reference |
| `44-predicate-only-optional-check` | 2 | 100 | 100 (2, skill-v0) | regression |
| `45-workflow-validation-cleanup` | 2 | 62 (56 to 67) | 100 (2, skill-v1) | reference |
| `46-normalized-product-feed` | 2 | 100 | 100 (2, skill-v0) | regression |
| `47-checked-boundary-fake-optional-list-cleanup` | 2 | 94 (94 to 95) | 100 (2, skill-v0) | reference |
| `48-workpad-feature-cleanup` | 2 | 43 (42 to 44) | 100 (2, skill-v0) | reference |
| `49-workspace-prompt-feature` | 2 | 64 (60 to 67) | 96 (94 to 97) (2, skill-v1) | reference |
| `50-command-sanitizer-feature` | 2 | 53 (44 to 62) | 96 (95 to 98) (2, skill-v2) | reference |
| `51-presence-selects-enum-value` | 2 | 42 (40 to 44) | 100 (99 to 100) (2, skill-v2) | evals |
| `52-findany-equivalent-optional-matches` | 2 | 100 | 100 (2, skill-v1) | regression |
| `53-domain-selection-lazy-fallback` | 2 | 99 (98 to 100) | 98 (96 to 100) (2, skill-v0) | reference |
| `54-optional-upsert-side-effect-boundary` | 2 | 100 | 100 (2, skill-v1) | reference |
| `55-side-effecting-ifpresentorelse-lookup` | 2 | 64 (63 to 65) | 100 (2, skill-v0) | evals |
| `56-optional-helper-trigger-lifecycle-refactor` | 2 | 61 (50 to 72) | 96 (95 to 96) (2, skill-v2) | reference |
| `57-catalog-validation-bound-once` | 2 | 64 (59 to 68) | 100 (1, skill-v2) | evals |
| `58-scoped-fallback-strategy-selection` | 2 | 30 on the corrected task (34 before) | 100 (2, final text) | reference |
| `59-checked-boundary-selection-cleanup` | 2 | 54 (50 to 57) | 90 (88 to 93) (2, skill-v2) | reference |

Placement followed the table: `13`, `48`, `51`, `55`, and `57` joined `10` in `evals/`, then the
hosted runs of 2026-10-21 sent `13` and `48` back here (baseline 100 on Tessl) and promoted `19`,
`35`, and `37` (see `evals/NUMBERING.md`); `04`,
`06`, `22`, `24`, `26`, `30`, `31`, `38`, `44`, `46`, and `52` moved to `evals-regression/`;
`48` and `49` came back from regression because the natural prompt fails unaided; the former main
scenarios `50` and `59` moved here because their skill arm sits at 90 to 97 on the current text.
`53` stays here although both arms are near 100 because its skill arm dipped to 96 in one local
run; its prompt now names the file to create, and the hosted run on that prompt
(`01a15e33-5353-7278-9944-b0c5c13b045f`) scored 100 in both arms, so a second clean hosted run
moves it to regression.
`54` stays here as the explicit-invocation coverage. `58` is the ScopedValue case from issue #77, rewritten
after the code review to start from an existing `ScopedValue` as the issue describes; unaided it
scores 30 (the `isBound()` branch stays; one run of two wrote no file), with the skill 100 in
both runs. Earlier drafts of the task bound the
value with `Carrier.get(Supplier)`, which Java 23 removed, and penalized the solver for
correcting it to `call`; the task now uses `call` itself. Its hosted both-arms run
(`01a15c16-e557-7343-a72a-49d6240fe607`) scored 100 unaided, so like `13` and `48` it stays
reference: solved on Tessl once, failed locally more often than not.

`33` and `45` fail unaided (54 and 62). On the 1.0.1 text (`skill-v0`) their skill arm scored 45
and 94 in one run each; on `skill-v1` both scored 100 twice, as the table shows. They wait here
until a hosted run shows the skill arm at 100, which the main-suite rule asks for before a
promotion.

## Scenario 60 for issue #78 (2026-10-21)

`60-usable-retry-hint-before-fallback` is the parsed-but-unusable retry hint from issue #78 in a
new domain (a payment gateway's `Retry-In` header). Local screen: 84 unaided in three runs (the
solver parses with a digits-only check, which rejects a negative value by accident of the regex and
then reads the Optional with `isPresent` and `get`), 99 with the skill (98 to 100). The gap is under
the 30-point main floor, so it is reference coverage. Its hosted placement run
(`01a15fb7-dba0-726a-b90f-5346cdba1596`) scored 100 in both arms, so like `13`, `48`, and `58` it
is solved on Tessl once and failed locally; a second clean hosted run moves it to regression.

## Hosted run against 1.0.2, cut off (2026-10-21)

Both arms, run `01a1604b-4e37-71f6-8737-adb2daf08687`, ended as failed when the organization's
Tessl credits ran out (the account switched to `blocked: true` mid-run). Forty of the forty-three
scenarios have at least one finished cell; every with-skill cell had the skill activated.
Percentages:

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `01-display-name` | 100 | 100 |
| `02-lazy-upsert` | 100 | 100 |
| `03-real-collection-stream` | 83 | 100 |
| `04-keep-findfirst` | 100 | 100 |
| `05-use-findany` | not run | 38 |
| `07-absence-as-error` | 100 | 100 |
| `08-nullable-interop` | 38 | 100 |
| `09-repeated-reads` | 100 | 100 |
| `10-fake-optional-list` | 100 | 100 |
| `11-lazy-cache-writing` | not run | 100 |
| `13-output-path-side-effect` | 95 | 100 |
| `14-review-null-workaround` | 100 | 100 |
| `15-review-loop-overcorrection` | 47 | 100 |
| `16-review-checked-helper` | 95 | 100 |
| `17-first-pass-optional-formatting` | 50 | 100 |
| `18-first-pass-selector-writing` | 75 | 100 |
| `20-review-legacy-null-boundary` | 92 | 100 |
| `21-review-optional-dto-overreach` | 100 | 100 |
| `23-first-pass-output-routing` | 45 | 100 |
| `25-review-single-optional-stream-loop` | 100 | 100 |
| `27-review-null-error-workaround` | 100 | 100 |
| `28-first-pass-card-move-plan` | 85 | 100 |
| `32-implement-workpad-upsert` | not run | 100 |
| `33-implement-command-sanitizer` | 50 | 100 |
| `34-implement-workspace-resolution` | 100 | 100 |
| `36-implement-card-move-if-configured` | 74 | 100 |
| `39-diagnostics-feature-cleanup` | 100 | 100 |
| `40-card-move-feature` | 80 | 100 |
| `41-setup-defaults-feature` | 58 | 100 |
| `42-primitive-optional-side-effect` | 100 | 100 |
| `43-tri-state-optional-boolean` | 100 | 100 |
| `45-workflow-validation-cleanup` | 42 | not run |
| `47-checked-boundary-fake-optional-list-cleanup` | 95 | 100 |
| `48-workpad-feature-cleanup` | 20 | 100 |
| `49-workspace-prompt-feature` | 61 | 100 |
| `50-command-sanitizer-feature` | 58 | 100 |
| `53-domain-selection-lazy-fallback` | 100 | 90 |
| `54-optional-upsert-side-effect-boundary` | not run | 100 |
| `56-optional-helper-trigger-lifecycle-refactor` | 50 | 100 |
| `58-scoped-fallback-strategy-selection` | 30 | 100 |

Two with-skill misses, each one run: `05-use-findany` kept `findFirst` and wrote a comment arguing
that encounter order is the contract for a `Set` lookup, and `53` wrapped the prompt's answer in
`Optional.ofNullable(...)` instead of keeping the checked prompt a plain branch. Their local
rescreen is recorded below. `48` scored 20 unaided here against 100 on its earlier hosted run, and
`58` 30 against 100; both are bimodal and stay reference.

`05` wrote no file in three local runs of three, because its prompt named none; the hosted cell
scored 6 of 16 for the same reason. Its prompt now asks for `FlagMatcher.java`, as `52` and `53`
were fixed earlier. `53` scored 98 (97 to 100) in three local runs with the skill, so its hosted 90
was a single slip.
`01`, `07`, `09`, `10`, `12`, and regression `06` had the same gap and now name their file too;
they had scored well only because the agent happened to write one.

## Hosted run of the remainder against 1.0.2 (2026-11-01)

Both arms, run `01a19905-f63c-760a-8068-9fdd88056e3a`, on the nine reference scenarios the cut-off
run left open: `45` (no with-skill cell), `12`, `59`, and `60` (no cell at all), and the prompts
that #155 changed to name their file (`01`, `05`, `07`, `09`, `10`, `12`). Regression `06`, the
seventh changed prompt, ran with context only in `01a19906-1bca-746f-86b1-43cbf7148eb2` and scored
100. Every with-skill cell had the skill activated and scored 100, so none of them needed a rerun.
Percentages:

| Scenario | Baseline | With skill | Classifier |
| --- | --- | --- | --- |
| `01-display-name` | 63 | 100 | main (37.5 pp) |
| `05-use-findany` | 0 | 100 | main (100 pp) |
| `07-absence-as-error` | 100 | 100 | regression |
| `09-repeated-reads` | 42 | 100 | main (58.3 pp) |
| `10-fake-optional-list` | 100 | 100 | regression |
| `12-selector-optional` | 50 | 100 | main (50 pp) |
| `45-workflow-validation-cleanup` | 56 | 100 | main (44.3 pp) |
| `59-checked-boundary-selection-cleanup` | 53 | 100 | main (46.7 pp) |
| `60-usable-retry-hint-before-fallback` | 93 | 100 | reference |

`53` had scored 90 with the skill in the cut-off run, when the solver ran the checked prompt
through `Optional.ofNullable(...)`. Its isolated rerun with both arms
(`01a1990f-dcbb-7541-84a1-740a83f3de65`) scored 100 with the skill and 76 unaided (the baseline read
the same Optional with `orElseGet` and then `isPresent`), so the 90 was a single slip. With these
runs every reference scenario has a with-skill cell at 100 on the 1.0.2 text. `53` stays reference:
its three hosted baselines are 100, 100, and 76.

The baseline misses are real Optional misses, not missing files: `05` replaced the stream with a
for-each loop and kept first-match semantics, `09` and `12` returned the code unchanged, and `01`
only flipped `isPresent()` to `isEmpty()`. `01` and `09` had scored 100 unaided in the cut-off run
on the prompt that named no file, so their baseline is bimodal.

The classifier's main recommendations come from one run each and are not acted on here: main
membership changes the public lift score and needs the capability-coverage check in
`docs/agents/evals.md`. `60` scored 93 unaided, so it stays reference rather than moving to
regression. `07` and `10` scored 100 in both arms on both hosted runs, so they moved to
`evals-regression/` (see `evals-regression/NUMBERING.md`).

## Former main scenarios 10, 19, and 35 (2026-11-02)

`10-first-pass-retry-backoff`, `19-first-pass-redacted-option`, and
`35-implement-diagnostics-command` came back from `evals/` because the runtime references carry
their expected answer as a worked example (see `evals/NUMBERING.md`). They keep their main-policy
checklists. In hosted run `01a19cac-5099-75d5-adec-f704024dd23c` they scored 19, 80, and 44
without the skill and 100 with it.

## The `flatMap` example moved to another domain (2026-11-06)

Section 1a of `references/optional-examples.md` was the `Retry-After` chain that sent `10` back
from main. It now shows an employee's manager and desk phone, with no header, parser, nullable
start, or computed fallback. The overlap check finds no shared identifiers or runs for `10` or
`60`, down from 4 identifiers for `10`. Task, criteria, and capability text of `10` are unchanged.

The numbers above were measured on the old text, so `10` stays here until a hosted run on the new
text. `SKILL.md` still shows a nullable source, `map`, `flatMap(this::parseValue)`, and
`orElseGet` in a quote domain. That is the same chain shape as the 60-point item of `10`, and the
overlap check doesn't read `SKILL.md`, so a clean check doesn't settle it.

`19` and `35` keep their overlap. Their examples, `CommandRedactor` and the selector and output
sink, are long, and `03`, `05`, `12`, `13`, `15`, `18`, `33`, `39`, and `50` share them too.

### Hosted run on the new text (2026-11-08)

Both arms, run `01a1ba83-fba7-7367-8c05-a83dcb9cd6b5`, on this branch at `82858dd`. The later
commits on the branch change only the constant-selection example in `SKILL.md` step 1, not the
quote snippet or anything else `10` touches.

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `10-first-pass-retry-backoff` | 20 | 100 |

The skill was activated in the with-skill cell. The baseline lost the 60-point item and the
20-point antipattern item. `scripts/classify_eval_result.py` recommends main: an 80-point gap
against the 30-point floor. The skill arm wrote `Optional.ofNullable(response)`, `flatMap` to the
header, `flatMap(this::parseRetryAfter)`, and `orElseGet` to the backoff, the shape of the
`SKILL.md` quote snippet above. So the skill still gets `10` right without the old example, but
the run can't show the solver worked the chain out without that snippet. Under the overlap rule in
`docs/agents/evals.md`, which now counts `SKILL.md` examples, the snippet is `10`'s 60-point
answer with renamed identifiers. `10` stays here unless martinfrancois decides the snippet is fine
in a main scenario or it changes, and #183 shows no loss elsewhere on this text.

## Promotion check of the six main candidates (2026-11-02)

`09` and `45` moved to `evals/` (numbers and runs in `evals/NUMBERING.md`). Four stay here:

- `01-display-name` scored 100 in both arms in hosted run `01a19cac-5099-75d5-adec-f704024dd23c`
  and 100 unaided in both local runs, on a 100-point main-policy checklist made for that run (an
  artifact item and a focus item added). It came back with its original 8-point checklist, so that
  run measured a checklist it no longer has. On the original checklist its hosted baselines are
  100 (cut-off run, older prompt) and 63, so it is bimodal; a second run at 100 in both arms on the
  current checklist would make it regression material.
- `05-use-findany` is the runtime references' `CommandRedactor` example with renamed identifiers,
  and its `findAny()` answer is in that example (see `evals/NUMBERING.md`). It also came back with
  its original 16-point checklist; its two hosted runs on the main-policy checklist (15 and 18
  without the skill, 98 and 100 with it) don't apply to the current one.
- `12-selector-optional` was not run: the runtime references carry its starting code and its
  better shape as a worked example. `13` has the same overlap with the output-sink example.
- `59-checked-boundary-selection-cleanup` scored 80 unaided and 100 with the skill in the same
  hosted run, a 20-point gap under the main floor. Its hosted baselines are now 53 and 80, and the
  local screen put it at 53 and 55 unaided.

## Reference run on the trimmed presence rule, cut off (2026-11-02)

Both arms, run `01a19ce3-d607-7398-8296-55e01f9ff557`, on the skill text of PR #173 (the
presence-read rule stated once). It ended as failed when the organization's Tessl credits were
blocked mid-run. Every with-skill cell that finished had the skill activated and scored 100;
`53` has no with-skill cell, and `59` and `60` have no baseline cell. Percentages:

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `01-display-name` | 100 | 100 |
| `02-lazy-upsert` | 100 | 100 |
| `03-real-collection-stream` | 92 | 100 |
| `04-keep-findfirst` | 100 | 100 |
| `05-use-findany` | 0 | 100 |
| `08-nullable-interop` | 92 | 100 |
| `10-first-pass-retry-backoff` | 44 | 100 |
| `11-lazy-cache-writing` | 100 | 100 |
| `12-selector-optional` | 71 | 100 |
| `13-output-path-side-effect` | 35 | 100 |
| `14-review-null-workaround` | 100 | 100 |
| `15-review-loop-overcorrection` | 23 | 100 |
| `16-review-checked-helper` | 88 | 100 |
| `17-first-pass-optional-formatting` | 97 | 100 |
| `18-first-pass-selector-writing` | 78 | 100 |
| `19-first-pass-redacted-option` | 77 | 100 |
| `20-review-legacy-null-boundary` | 90 | 100 |
| `21-review-optional-dto-overreach` | 95 | 100 |
| `23-first-pass-output-routing` | 100 | 100 |
| `25-review-single-optional-stream-loop` | 100 | 100 |
| `27-review-null-error-workaround` | 100 | 100 |
| `28-first-pass-card-move-plan` | 80 | 100 |
| `32-implement-workpad-upsert` | 53 | 100 |
| `33-implement-command-sanitizer` | 51 | 100 |
| `34-implement-workspace-resolution` | 100 | 100 |
| `35-implement-diagnostics-command` | 52 | 100 |
| `36-implement-card-move-if-configured` | 73 | 100 |
| `39-diagnostics-feature-cleanup` | 100 | 100 |
| `40-card-move-feature` | 84 | 100 |
| `41-setup-defaults-feature` | 100 | 100 |
| `42-primitive-optional-side-effect` | 100 | 100 |
| `43-tri-state-optional-boolean` | 95 | 100 |
| `47-checked-boundary-fake-optional-list-cleanup` | 92 | 100 |
| `48-workpad-feature-cleanup` | 20 | 100 |
| `49-workspace-prompt-feature` | 65 | 100 |
| `50-command-sanitizer-feature` | 55 | 100 |
| `53-domain-selection-lazy-fallback` | 100 | not run |
| `54-optional-upsert-side-effect-boundary` | 99 | 100 |
| `56-optional-helper-trigger-lifecycle-refactor` | 52 | 100 |
| `58-scoped-fallback-strategy-selection` | 100 | 100 |
| `59-checked-boundary-selection-cleanup` | not run | 100 |
| `60-usable-retry-hint-before-fallback` | not run | 100 |

Still owed on this text: `53` with the skill. No placement moved on this run. `56` is the only
reference scenario that scored 100 with the skill and at least 30 points under 100 unaided on both
hosted runs (50 and 52) without overlapping a worked example in the runtime references; `15`,
`33`, `49`, and `50` fail unaided on both runs too, but they are the `CommandRedactor` and
`WorkspaceSelector` examples with renamed identifiers.

## Reference 53 on the trimmed presence rule (2026-11-08)

`53-domain-selection-lazy-fallback`, the cell the cut-off run above left owed, ran with both arms
in `01a1ba83-9dd1-7232-8322-001e662e2aed` on `main` at `a809475`, whose skill text is the PR #173
text. It scored 100 without the skill and 100 with it, skill activated. Every reference scenario
now has a with-skill cell at 100 on this text. `53` stays here, as the 2026-10-21 notes above
decided after its earlier clean hosted runs.

## Former main scenario 09 (2026-11-02)

`09-repeated-reads` came back from `evals/` because it scored 100 without the skill in
`01a19cda-1b44-71b3-ba4e-50c2b77e0001` (see `evals/NUMBERING.md`). It keeps its main-policy checklist.

## 56 reweighted to the main policy (2026-11-02)

`56-optional-helper-trigger-lifecycle-refactor` is the promotion candidate for main. On both
hosted runs it scored 100 with the skill and at least 30 points under 100 without it (50 in
`01a1604b-4e37-71f6-8737-adb2daf08687`, 52 in `01a19ce3-d607-7398-8296-55e01f9ff557`), no worked
example in the runtime references has its starting code or answer, and main has no scenario
where a domain helper takes the selected value instead of the Optional. Its checklist now follows
the main policy, 15 safety (5 artifact, 10 behavior), 80 Optional quality (22, 26, 16, 16), and 5
maintainability; item names and descriptions are unchanged.

Local screen on the new checklist (DeepSeek V4.1 Flash, Haiku judge, not hosted evidence): 45 and
48 without the skill in two runs, 90 (81 to 99) with it in three runs. Two skill runs lost 11 and
17 points on the boundary items: the solver called `ifPresent` inside
`requireExistingExplicitWorkflow` but kept its `Optional<Path>` parameter, and the judge gave part
credit. The other point lost twice is on "Preserves validation behavior". On the old checklist the
local skill arm had scored 95 and 96 (`skill-v2` text), against 100 on both hosted runs, so the
hosted run decides.

It stays in reference until one targeted hosted run with both arms on this checklist, after the
credit reset on 2026-12-01:

```bash
scripts/run_eval_suite.sh reference 56-optional-helper-trigger-lifecycle-refactor -- --label "56 on the main-policy checklist"
```

A with-skill result under 100 there keeps it in reference for a fix in place.

## 56 moved to main (2026-11-08)

The targeted run above happened on 2026-11-08, earlier than the credit reset it waited for:
`01a1ba83-cf72-76dd-b786-56091b3bc4f7`, 42 without the skill and 100 with it, skill activated.
`56` moved to `evals/`; `evals/NUMBERING.md` has the main totals.

## Reference on the prose constant-selection rule (2026-11-09)

Every reference scenario ran with both arms on the final text of #181, run
`01a1be6f-96ec-72a9-8101-0f79234779ba`, skill activated in every with-skill cell. Forty of the
42 scored 100 with the skill. The two misses:

- `54-optional-upsert-side-effect-boundary` scored 63, keeping two pipelines over the same
  `Optional`. Its isolated rerun, `01a1be79-037a-7223-a682-6d3e02dbb4ae`, scored 100 in both runs.
- `33-implement-command-sanitizer` scored 83, then 83 and 100 in the rerun above, 86, 100, and 100
  in `01a1be90-f4fc-71b3-aef3-acdfaad4e2ee`, and 100, 48, 100, 100, and 96 in
  `01a1beac-cfc9-77ef-bcbe-03e070544b98`: 100 in six of eleven runs. The 83s and the 86 used
  `findFirst()` where any match is equivalent, losing most of "Uses findAny for equivalent matches"
  and part of "Uses real collection Optional lookup"; the first 83 of the rerun also lost two points
  on "Avoids overcomplicated loop control". The 48 used `Set.contains` and no `Optional` at all, and
  the 96 lost three points on "Uses Optional result directly". On the released 1.0.4 text it scored
  88, 100, and 100 in `01a1be82-b088-75dc-a754-e21f6e38d68e` and 100, 78, 100, 100, and 100 in
  `01a1beac-cfb6-7797-9d5d-91f1df793440`: 100 in six of eight. The 78 used `findFirst()` for one
  match path and `Set.contains` for the other, and the 88 used `findAny()` for one match path and
  `Set.contains` for the other, losing points on the same two items. The `findFirst()` miss predates
  #181. The no-`Optional` 48 appeared once, on this text only; eleven and eight runs can't tell
  whether #181 makes it likelier, and nothing in the #181 diff touches lookups or `findAny`. #188
  tracks `33`.

## Checklists rewritten for the Sonnet 5.5 judge (2026-12-14)

Tessl's judge was `claude-sonnet-4-6` in the runs of 2026-11-09 and is `claude-sonnet-5-5` in the
runs of 2026-12-14 (the `score` task of each `runMetadata` entry in `tessl eval view --json`). The
new judge takes points on open-ended items for things no task forbids, such as an added test file,
a `public` modifier, a record or a private helper:

| Check on the old checklists | Sonnet 4.6 | Sonnet 5.5 |
| --- | --- | --- |
| 29 hosted solutions of `33` and `50`, 3 gradings each: gradings at 100 | 79 of 87 | 11 of 87 |
| 65 with-skill solutions of the November suite runs: solutions at 100 | 62 (hosted) | 48 (in both of 2 gradings) |
| Hosted with-skill runs of `33` at 100 | 12 of 19 on 2026-11-09 | 0 of 36 on 2026-12-14 |

The 36 runs of 2026-12-14 used about 30 different skill texts and averaged 82; 32 runs of `50`
averaged 89 with none at 100. "Avoids overcomplicated loop control" lost points in 31 of the 36
and "Avoids fake or noisy rewrites" in 32 of the 32, whatever the text said. Rewording the skill
could not fix that, so the checklists changed instead.

### What changed

- 43 items in 28 scenarios now say what earns full marks, list the defects with a fixed
  deduction for each, and name what costs nothing. Item names and weights are unchanged. Main:
  `37`, `45`, `51`, `55`, `56`, `57`. Reference: `09`, `10`, `13`, `14`, `15`, `16`, `17`, `19`,
  `21`, `32`, `33`, `35`, `43`, `48`, `49`, `50`, `54`, `58`, `59`, `60`. Regression:
  `04-frontmatter-port-feature`, `52`.
- `33` asked for a stream that returns `Optional`, which its task never states: the task lists
  behavior only. A helper that loops over the options, returns the redacted text from inside the
  loop and the unchanged argument after it scored 41, although it has no `null` and no `Optional`
  to misuse. That shape now earns full marks, as does a parsed option name tested with
  `contains`, and the `context` line says so. A helper that returns `null` for "no match" (53),
  `findFirst()` where any match would do (87), a presence check followed by a read, and a search
  loop nested in the argument loop keep their cost. This is the criteria fix #188 allows when a
  scenario expects more than its task states.
- `50` treats the helper loop the same way. Its old "Keeps option matching centralized" item
  already accepted a loop, while the two heavy items left that to the judge.
- In `33` and `50` a presence test whose result is only used as a boolean costs nothing, also
  beside a `map` or `orElse` on the same Optional. Their original items named value reads only:
  `isPresent()` or `isEmpty()` followed by `get()` or `orElseThrow()`.
- `16` and `49` accept either presence test and either read at the checked boundary, as their
  original items did ("an explicit isEmpty branch with configured.orElseThrow(), or an equivalent
  clear branch").
- `09` and `14`: the answer each checklist names, `target.map(ListRef::id)` and
  `user.map(User::displayName).orElse("Anonymous")`, treats a record whose component is null as
  absent, which the original code does not. Their behavior items now list the results they
  grade and put that input outside the item.

### How the new checklists grade

All gradings below are Sonnet 5.5 through `claude -p` with the prompt of
`scripts/local_screen_judge.py`, on solutions downloaded from hosted runs.

| Set | Solutions | Result |
| --- | --- | --- |
| November suite runs, all 61 scenarios | 65 with skill, 4 gradings each | The same 62 solutions the hosted Sonnet 4.6 judge scored 100 score 100 in all four gradings. The other three are the two `findFirst()` runs of `33` (87 four times, and 80 four times for the one that also splits its lookup into two pipelines) and the `54` miss (61 or 62). |
| November suite runs, the 48 scenarios with a run without the skill | 52 without skill, 2 gradings each | Mean 71.9, against 73.2 hosted in November; 12 at 100 in both gradings, against 16 hosted. The two gradings agree on 34 and differ by up to 5 points on the rest, mostly on items this change did not rewrite. |
| `33`, runs of 2026-11-09 and 2026-12-14 | 57 with skill, 47 without, 2 gradings each | The two gradings agree on all 104. Without skill: mean 63, 36 of 47 at 53 for a helper that returns `null`, 10 at 100. With skill, across about 30 skill texts: 46 at 100, 7 at 53, 4 at 82 or 87. |
| `50`, runs of 2026-12-14 | 35 with skill, 35 without, 2 gradings each | The two gradings agree on all 70. With skill, across about 30 skill texts: 35 at 100. Without skill: mean 68, 12 at 100, 18 at 55 for a presence check followed by a read. |

The two suite rows were graded on the final wording. One of the four gradings of `32` took half
a point for an unused import, so its artifact item was pinned too, and four more gradings of that
solution scored 100. The rows for `33` and `50` were graded one
revision earlier, before `getAsInt()`, `getAsLong()` and `getAsDouble()` were named in the
guarded-read deduction.

Two hosted runs were graded by Tessl on earlier wordings of `33` and `50`
(`01a275ae-1eaf-766c-9fa1-5ff775d4c533`, `01a275d6-6c8d-73dd-9ab0-c8b9b0f0bb53`). Regrading their
22 solutions locally on the wording each run used gave the hosted score in 44 of 44 gradings. On
the old checklists the same local judge moved one solution of `50` from 95 to 79 between two
gradings. `python3 scripts/replay_hosted.py <run> --repeats 2` replays a hosted run against the
checklists in the checkout.

### Hosted runs

| Run | Skill text | Scenario | With skill | Without skill |
| --- | --- | --- | --- | --- |
| `01a275f8-186e-762d-b60d-7e899c1a750b` | released | `50`, 3 runs | 100, 100, 100 | 100, 88, 43 |
| `01a275f7-a2ee-7652-b8f8-43e403fa06a5` | #181 | `33`, 10 runs | 8 at 100, 2 at 53 | not run |
| `01a275f7-c461-72d6-a8b4-16b86435f0d9` | #181 plus a lookup rule that was not kept | `33`, 10 runs | 9 at 100, 1 at 53 | not run |

Replayed locally, all 20 runs of `33` and the three with-skill runs of `50` got the hosted score
in both of two gradings. The 88 and the 43 of `50` scored 100 and 55 locally: the hosted judge
applied "the same search runs twice" to two `contains` calls and "an Optional created only to
chain on it" to a helper that returns `Optional.of(...)`. Both phrases were pinned after these
runs. The wording for a lookup that runs twice and for a presence test changed after them too,
so the three runs predate the final wording. The next hosted reference run is the first on it.

`33` is not at 100 in every run with the skill. In 3 of these 20 runs, and in 7 of 40 runs on
four other candidate skill texts, the solver wrote a helper that returns `null`, although the
skill was loaded in every one of them. No skill wording tried changed that rate by more than two
runs of the same text differ, so this change adds no lookup rule to the skill. #188 tracks it.

## The always-on rule and `33` (2026-12-14)

`rules/java-optionals.md` is new. Tessl installs it into the agent's standing instructions, so the
solver has it before it reads the task. It was added because the solver ignored two statements of
`SKILL.md` in `33` at a steady rate, whatever the wording: across the 60 with-skill runs of the
table above and of four other candidate texts, 10 returned `null` from a lookup helper and 6
ended the lookup in `findFirst()`. On the final wording of the checklist those shapes score 53
and 87. The skill was activated in all 16.

`33` with the skill, ten runs each. The scores are Tessl's. The checklist was reworded between
the first three runs and the fourth; replayed locally on the final wording, the first three keep
every score except the 87, which becomes 92:

| Runtime text | Runs | Scores | Null helper or `findFirst()` |
| --- | --- | --- | --- |
| #181, no rule | `01a275f7-a2ee-7652-b8f8-43e403fa06a5` | 8 at 100, 2 at 53 | 2 of 10 |
| #181 and the rule, first wording (five rules) | `01a27614-07ae-76e7-b0c0-ddfac88b9de8`, `01a2762e-f66e-75a2-9f21-30bc91c47a35` | 19 at 100, 1 at 87 | 0 of 20 |
| #181 and the rule, two rules | `01a27661-01be-7567-857f-b5ad9c6ae336` | 8 at 100, 2 at 92 | 0 of 10 |

The three runs under 100 with the rule all split the lookup into one pipeline for the exact form
and one for the `option=value` form. The 87 lost 6 points for that on the lookup item and 4 on
"Uses Optional result directly"; the final wording counts it once, in the lookup item. That is 3
of 30, and nothing in the rule or the skill addresses it beyond the worked example. #188 tracks
`33`.

### Why the rule holds two rules only

The first wording also told the solver to consume an `Optional` once and to keep a plain branch at
checked IO. A code review found those two broader than `SKILL.md`, so a second wording spelled out
their limits: a presence check that reads no value is fine, and at a checked boundary the code
returns from the empty guard and then reads the value. On that wording the main run
`01a27657-8935-77cd-bb87-fdd8a1dbade8` scored 44 on `56`, whose solution kept the `isEmpty()` and
`get()` the task asks to remove, and 92 on `45` for an `isEmpty()` pre-check. `56` scored 100 in
the three main runs on the other wordings. One run is thin evidence, but the miss is the code that
sentence describes, so the rule now holds only the two statements the solver was measured
ignoring, and every exception stays in `SKILL.md`. `docs/agents/skill-behavior.md` records that
as a maintenance rule.

## Reference with the skill on the Sonnet 5.5 judge (2026-12-14)

All 42 reference scenarios ran once with the skill on the text with the two-rule file, run
`01a27675-26b5-719d-ab5b-87fe6dd2ed36`. The skill was activated in every cell. 36 scored 100,
`33`, `50` and `54` among them. The other six:

| Scenario | Score | What the judge took points for |
| --- | --- | --- |
| `60-usable-retry-hint-before-fallback` | 91 | the negative check sits in `parseRetryIn`, not in a `filter` of the pipeline |
| `08-nullable-interop` | 95 | the review calls a boundary change an API change, "framing slightly muddled" |
| `14-review-null-workaround` | 96 | "slightly less explicit about being the same smell" |
| `15-review-loop-overcorrection` | 96 | the review gives "the project rule" as its reason |
| `41-setup-defaults-feature` | 98 | `orElseGet` nesting where the item names `or()` |
| `53-domain-selection-lazy-fallback` | 99 | a stream over the varargs names, "a slight extra" |

None of the six solutions has a defect its task names. Replayed with the local judge on the old
wording, `53`, `15` and `60` scored 100 in both gradings, while `08` scored 87 and 91 against 95
hosted, so the items left the size of a deduction to the judge. Seven items in the six scenarios
now list what earns full marks and what each defect costs; names and weights are unchanged. On the
new wording the six hosted solutions score 100 in each of three local gradings, and the November
solutions keep their grades: with the skill 100 in every grading, without it 45 for `08` (50
before), 26 for `15`, 58 for `41`, 100 for `14` and `53`, 98 and 99 for `60` (97 and 96 before).

The review of `15` cited the rule file as its reason, and the review of `08` quoted the skill.
`SKILL.md` step 7 and the rule now say to explain the Java behavior instead. The six scenarios
then ran again with the skill, on that text and the new wording, run
`01a2768c-aa0d-76fe-83cf-695a46e59985`: 100 in all six.

Not run, because Tessl blocked hosted runs while the main run on the same text was under way
(`blocked: true` at 5,080 credits): the reference suite without the skill on the Sonnet 5.5
judge, and the 36 other reference scenarios on the text with the step 7 sentence. #183 lists the
commands.
