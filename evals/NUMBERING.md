# Scenario Numbering

The main eval set keeps historical scenario numbers so hosted run comparisons and PR discussion
links stay understandable. Gaps are intentional when scenarios move to `evals-reference/` or
`evals-regression/`.

## Rebuild for the deepseek-v4.1-flash solver (2026-10-21)

The suite was rebuilt from the local screen in `docs/agents/local-screening.md` (DeepSeek V4.1
Flash, the model behind Tessl's default solver; a Claude Haiku judge; not hosted evidence). Of
the former main scenarios, `04` scored 100 unaided and moved to regression, `11` (now reference
`59`) and `50` fail unaided but their skill arm sits at 90 to 97, so they wait in reference.

The scenarios here are the natural prompts whose baseline sits at least 30 points under 100
and whose skill arm reached 100 locally. `13`, `48`, `51`, `55`, and `57` were reweighted to the
main policy (15 safety, 80 Optional-quality, 5 maintainability) when they moved; `13` also grew
from 12 to 100 points and gained an artifact and a focus item.

| Scenario | Runs | Without skill (1.0.1 criteria) | What the solver does unaided |
| --- | --- | --- | --- |
| `10-first-pass-retry-backoff` | 2 | 32 (30 to 34) | null checks and `isPresent()` plus `get()` for the header and the parse |
| `13-output-path-side-effect` | 2 | 42 | keeps `isPresent()` and `orElseThrow()` around the write |
| `48-workpad-feature-cleanup` | 2 | 43 (42 to 44) | `isPresent()` then `get()` for the update-or-create decision |
| `51-presence-selects-enum-value` | 2 | 42 (40 to 44) | keeps the `isPresent()` ternary, sometimes inside a new helper |
| `55-side-effecting-ifpresentorelse-lookup` | 2 | 64 (63 to 65) | `isPresent()` then `orElseThrow()` for the lookup branch |
| `57-catalog-validation-bound-once` | 2 | 64 (59 to 68) | `isPresent()` paired with `get()` twice in the validator |

### After the reweighting, on the final skill text (2026-10-21)

Baseline two runs each against the main-policy checklists (six for `13`, which is bimodal), skill
arm three runs each (`57` six, after its "binds once" item was reworded to say it judges one
method, not whether two methods may each call the catalog):

| Scenario | Without skill | With skill |
| --- | --- | --- |
| `10-first-pass-retry-backoff` | 41 (31 to 50) | 99 (97 to 100): the local judge docks a point for a hand-written digit scan |
| `13-output-path-side-effect` | 57 (35 in three runs, 100 in three) | 100 |
| `48-workpad-feature-cleanup` | 23 (19 to 27) | 100 |
| `51-presence-selects-enum-value` | 37 (36 to 38) | 100 |
| `55-side-effecting-ifpresentorelse-lookup` | 40 (39 to 40) | 100 |
| `57-catalog-validation-bound-once` | 46 (42 to 50) | 100 |

Hosted confirmation of the main suite with both arms is recorded here when it exists.

## Hosted run on the PR #142 text (2026-10-21)

Both arms, run `01a15bf4-3181-75bf-b471-984b8b2cd5e3`, default solver, the six scenarios placed
by the local screen:

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `10-first-pass-retry-backoff` | 19 | 100 |
| `13-output-path-side-effect` | 100 | 100 |
| `48-workpad-feature-cleanup` | 100 | 100 |
| `51-presence-selects-enum-value` | 35 | 100 |
| `55-side-effecting-ifpresentorelse-lookup` | 35 | 100 |
| `57-catalog-validation-bound-once` | 43 | 100 |

`13` and `48` solved unaided on this run (`13` is bimodal locally; `48` had scored 19 to 44 in
four local runs) and moved to `evals-reference/`, since the main floor is a 30-point gap on the
hosted run. The main suite is `10`, `51`, `55`, `57`: 132 without the skill against 400 with it.
`19`, `35`, and `37` (local baselines 58, 60, 69; skill arm 100) were reweighted to the main policy
and run hosted as the next candidates in `01a15bfa-b287-71d3-b44d-bc199631c480`:

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `19-first-pass-redacted-option` | 65 | 100 |
| `35-implement-diagnostics-command` | 52 | 100 |
| `37-implement-frontmatter-port` | 60 | 100 |

All three clear the 30-point floor and joined the suite. After the code review, `51` lost a
sentence that hinted at the fix and screened at 37 to 41 unaided in four runs of six (88 and 100
in the other two), and its skill arm stayed at 100 in every run; `57` scored 100 in four runs of
four with the skill after its binding item was reworded to judge one method. The main suite is `10`, `19`, `35`,
`37`, `51`, `55`, `57`: 309 without the skill against 700 with it on these two hosted runs, about
2.3x. The whole suite then ran on the text after the code review (commit `44ca38a`) in
`01a15c11-3ac0-7586-a566-3cff1dd3955d` (2026-10-21, both arms):

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `10-first-pass-retry-backoff` | 34 | 100 |
| `19-first-pass-redacted-option` | 45 | 100 |
| `35-implement-diagnostics-command` | 44 | 100 |
| `37-implement-frontmatter-port` | 54 | 100 |
| `51-presence-selects-enum-value` | 33 | 98 |
| `55-side-effecting-ifpresentorelse-lookup` | 35 | 100 |
| `57-catalog-validation-bound-once` | 35 | 100 |

280 without the skill against 698 with it. `51` lost two points for routing the audit branch
through `ifPresent`, which the skill text had allowed next to a plain branch; the rule now keeps
a present branch that also writes something as a plain branch. `51` then ran targeted twice,
once on the text before that rule (`01a15c17-6b8e-779d-b95e-7821ec3a34d9`) and once on the final
text (`01a15c17-f69d-778f-b366-a392b597cc21`): 33 without the skill and 100 with it both times.
`58` ran as a further candidate (`01a15c16-e557-7343-a72a-49d6240fe607`) and scored 100 in
both arms, so it stays in reference.

Two wording commits to the skill followed the run above, so the whole suite ran once more on the
final text (commit `83ea794` of the skill) in `01a15c21-7bb2-73fe-813e-d177ea0f2a88`:

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `10-first-pass-retry-backoff` | 24 | 100 |
| `19-first-pass-redacted-option` | 80 | 100 |
| `35-implement-diagnostics-command` | 58 | 100 |
| `37-implement-frontmatter-port` | 59 | 100 |
| `51-presence-selects-enum-value` | 29 | 100 |
| `55-side-effecting-ifpresentorelse-lookup` | 35 | 100 |
| `57-catalog-validation-bound-once` | 53 | 100 |

338 without the skill against 700 with it, about 2.1x; every main scenario at 100 with the
skill on the text that ships. `19` swings between 45 and 80 unaided across runs, which the
baseline columns of the three runs above show.

## Scenarios whose answer is a skill example (2026-11-02)

`10`, `19`, and `35` moved to `evals-reference/` under the rule in `docs/agents/evals.md`: a
scenario whose starting code, or the behavior its task specifies, and its expected answer both
appear as a worked example in the runtime references is not main evidence, identifiers renamed or
not.

- `10-first-pass-retry-backoff`: the references' `flatMap` example has the same nullable response,
  the same `Retry-After` header, `parseRetryAfter`, and the better shape
  `Optional.ofNullable(response).flatMap(...).flatMap(this::parseRetryAfter).orElseGet(...)`, which
  is the scenario's 60-point item.
- `19-first-pass-redacted-option`: the task has no starting code, but it specifies the
  `CommandRedactor` lookup (a `Set` of options matched on `equals` or `startsWith(option + "=")`),
  and the example's better shape ends in `findAny()`.
- `35-implement-diagnostics-command`: the selector and output-sink examples rewritten as an
  implementation task; both better shapes are in the references.

The four that stay, `37`, `51`, `55`, `57`, overlap the references only through Optional API names
or a one-line prose description of a general rule; each `criteria-meta.json` says which in
`runtime_reference_overlap_rationale`. In hosted run `01a19cac-5099-75d5-adec-f704024dd23c` they
scored 183 without the skill against 400 with it, about 2.19x. Main now has no `findAny`, retry
header, or selector scenario; moving those skill examples to another domain would let the three
scenarios come back.

## Promotion of the six reference candidates (2026-11-02)

The reference run on the 1.0.2 text recommended main for `01`, `05`, `09`, `12`, `45`, and `59`
from one run each (see `evals-reference/NUMBERING.md`). `12` was not run: it is the selector
example in the runtime references, starting code and better shape included. For the runs below,
`01`, `05`, `09`, and `45` were reweighted to the main policy (15 safety, 80 Optional quality, 5
maintainability, 100 points); `01`, `05`, and `09` gained an artifact item and a focus item.
`59` kept its documented 60-point checklist, whose ratio already matches.

Local screen on the main-policy checklists (DeepSeek V4.1 Flash, Haiku judge, not hosted evidence):

| Scenario | Without skill | With skill |
| --- | --- | --- |
| `01-display-name` | 100 (2 runs) | 100 (2) |
| `05-use-findany` | 62 (12 to 100, 6 runs: 12, 15, 45, and three 100s) | 100 (2) |
| `09-repeated-reads` | 99 (93 to 100, 6) | 94 (92 to 95, 2), then 100 (2) after the reword below |
| `45-workflow-validation-cleanup` | 51 (47 to 55, 2) | 100 (2) |
| `59-checked-boundary-selection-cleanup` | 54 (53 to 55, 2) | 76 (70 to 90, 4) |

`09` lost points with the skill only on "Binds or maps once", whose old wording ("Uses map plus a
helper") let the judge demand a named helper for a correct `filter(...).map(...).orElse(card)`
chain; it now says the helper is optional. The local judge docked `59` for an `isEmpty()` guard
whose empty branch prompts and throws `IOException`, a shape its checklist awards full credit,
so `59` went to the hosted run unchanged.

Hosted run of the twelve-scenario suite with both arms, `01a19cac-5099-75d5-adec-f704024dd23c`,
on the 1.0.2 skill text; every with-skill cell had the skill activated:

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `01-display-name` | 100 | 100 |
| `05-use-findany` | 15 | 98 |
| `09-repeated-reads` | 35 | 100 |
| `10-first-pass-retry-backoff` | 19 | 100 |
| `19-first-pass-redacted-option` | 80 | 100 |
| `35-implement-diagnostics-command` | 44 | 100 |
| `37-implement-frontmatter-port` | 55 | 100 |
| `45-workflow-validation-cleanup` | 55 | 100 |
| `51-presence-selects-enum-value` | 40 | 100 |
| `55-side-effecting-ifpresentorelse-lookup` | 35 | 100 |
| `57-catalog-validation-bound-once` | 53 | 100 |
| `59-checked-boundary-selection-cleanup` | 80 | 100 |

`09` and `45` joined main. `01` solved unaided and `59` missed the 30-point floor by ten points,
so both stay in `evals-reference/`. `05` lost two points with the skill on its new focus item for
moving the match condition into a private helper; the item was reworded to allow that, and the
targeted rerun `01a19cb7-c943-7411-813a-b961529c7126` scored 18 without the skill and 100 with
it. Review then found that `05` is the references' `CommandRedactor` example with renamed
identifiers: a `Set` stream filtered on `arg.equals(x) || arg.startsWith(x + "=")` ending in
`findFirst()`, whose better shape uses `findAny()`, the item worth 50 of its 100 points. Under the
rule in `docs/agents/evals.md` it stays in reference too.

Capability coverage, which the promotion rule asks for besides the 30-point gap: at promotion,
`45`'s capability text was a copy of `37`'s (and `35`'s, now in reference), Optional fallback logic
in an implementation task, and `09`'s bind-once cleanup overlaps the bind-once item of `57`. Neither
counted as a new capability area; martinfrancois's go-ahead to promote these candidates is the
reason they moved. `05`'s capability matched `19`'s. `45` is a cleanup task, and its capability text
now describes the multi-field validation it tests.

The main suite is `09`, `37`, `45`, `51`, `55`, `57`: 273 without the skill against 600 with it
in `01a19cac-5099-75d5-adec-f704024dd23c`, about 2.20x.

## Hosted run after the presence-read rule was stated once (2026-11-02)

The skill text changed after the 1.0.3 release: the rule against reading a value again after a
presence check is now stated once in the workflow, and the step 8 scan points to Hard Stops
instead of linking `hard-stops.md` a third time. Both arms, run
`01a19cda-1b44-71b3-ba4e-50c2b77e0001`; every with-skill cell had the skill activated:

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `09-repeated-reads` | 100 | 100 |
| `37-implement-frontmatter-port` | 100 | 100 |
| `45-workflow-validation-cleanup` | 35 | 100 |
| `51-presence-selects-enum-value` | 38 | 100 |
| `55-side-effecting-ifpresentorelse-lookup` | 35 | 100 |
| `57-catalog-validation-bound-once` | 45 | 100 |

353 without the skill against 600 with it, about 1.70x. `09` scored 35 and `37` 55 unaided in
`01a19cac-5099-75d5-adec-f704024dd23c`, so both swing between runs; neither moved on one run.

## 09 moved to reference (2026-11-02)

`09-repeated-reads` scored 100 without the skill in `01a19cda-1b44-71b3-ba4e-50c2b77e0001`, a
0-point gap. The main floor is a 30-point gap on the hosted run, and `13` and `48` moved to
`evals-reference/` after one such run (see "Hosted run on the PR #142 text" above), so `09`
follows them. Its hosted baselines on the current checklist are 35 and 100; the local screen
(DeepSeek V4.1 Flash, Haiku judge, not hosted evidence) scored it 100 unaided in three runs of
three, as it had at 93 to 100 in six runs before the promotion. Task, criteria, and capability
text are unchanged.

`37` also scored 100 unaided in that run, but its hosted baselines are 60, 54, 59, 55, and 100,
and the local screen scored it 40 to 45 unaided in three runs, so it fails unaided far more often
than not and stays. The main suite is `37`, `45`, `51`, `55`, `57`: 253 without the skill
against 500 with it in `01a19cda-1b44-71b3-ba4e-50c2b77e0001`, about 1.98x.

## 56 joined main (2026-11-08)

`56-optional-helper-trigger-lifecycle-refactor` ran once on its main-policy checklist with both
arms, run `01a1ba83-cf72-76dd-b786-56091b3bc4f7`, on the skill text of `main` at `a809475`
(unchanged since the presence-read rule was stated once). The with-skill cell had the skill
activated.

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `56-optional-helper-trigger-lifecycle-refactor` | 42 | 100 |

`scripts/classify_eval_result.py` recommends main: a 58-point gap against the 30-point floor. Its
earlier hosted runs, on the old checklist, scored 50 and 52 without the skill and 100 with it. The
overlap check passes it in main on its recorded rationale. The composition check from
java-functional-style-skill `a44d37f` scored it 100 with both skills activated, run
`01a1ba8f-5aca-7269-bf3c-220c4ffce139`. The local screen had put the skill arm at 74 to 99 over
seven runs (see #176), docking a helper that keeps its `Optional<Path>` parameter and calls
`ifPresent` inside. The hosted with-skill solution has that same shape, with the selected `Path`
passed on to `validateWorkerWorkflowPath`, and the hosted judge gave it full marks on both boundary
items. The local judge was stricter than the hosted one here, so the skill text stays as it is.

The main suite is `37`, `45`, `51`, `55`, `56`, `57`. Adding `56` to the 253 and 500 of
`01a19cda-1b44-71b3-ba4e-50c2b77e0001` gives 295 without the skill against 600 with it, about 2.03x,
a sum of two runs rather than one run's result. That is just above the 2x floor, and one publish run
can land under it two ways: `37` swings between 54 and 100 unaided, and a `56` skill arm that loses
more than 10 points for the same helper shape, as the local judge did, takes the suite to 2x or
below.

## The constant-selection example moved to another domain (2026-11-08)

`SKILL.md` workflow step 1 showed `promoCode.isPresent() ? Shipping.EXPRESS : Shipping.STANDARD`
becoming `promoCode.map(code -> Shipping.EXPRESS).orElse(Shipping.STANDARD)`, then the rule that a
present branch that also does something before returning its value stays a plain `if`. That was
`51`'s starting ternary and its 35-point answer with renamed identifiers. The overlap check reads
only `references/`, not `SKILL.md`, so it never flagged this.

The example now shows an `if`/`else` that assigns one of two `Duration` constants, `PROXY_TIMEOUT`
or `DIRECT_TIMEOUT`, from `proxy.isPresent()`. The side-effect rule now says "also does other
work" instead of "before returning its value", because the example assigns instead of returning.
martinfrancois chose this rewrite over moving `51` to reference, so `51` stays in main. Its task,
criteria, and capability text are unchanged.

One overlap remained. Any code example of this rule ends in `map(ignored -> A).orElse(B)`, which is
`51`'s answer whatever the names. The side-effect sentence names logging, close to `51`'s audit
call, but it is a one-line prose rule, which `docs/agents/evals.md` exempts. The runs above measured
the old text; #183 tracks the hosted runs on the new one.

## 51 with a code example and with a prose rule (2026-11-09)

The overlap rule did not say whether the `Duration` example still counted as `51`'s answer, so `51`
ran with the skill only, eight times on each text, on the branch of #181 before its rebase onto
1.0.4. The two texts differed only in step 1. The skill was activated in every run.

| `SKILL.md` step 1 | Runs | Scores | Total |
| --- | --- | --- | --- |
| `Duration` code example | `01a1be5a-5750-77d1-9b6e-e1c2577c2c42` (3), `01a1be5f-fddd-747f-bcaa-ad68a5e16088` (5) | 100 in all | 800 of 800 |
| Prose rule only | `01a1be59-e75f-7312-bb98-7c3a1b1e24bb` (3), `01a1be5f-f087-720e-a834-84b0dfa6a174` (5) | 100 in seven, 98 in one | 798 of 800 |

The 98 lost two points on "Avoids Optional antipatterns" for a private `choiceFor` helper that picks
the enum. Every answer item scored full on both texts. The rule martinfrancois set for this case
keeps the code example only if `51` scores no higher with it, and 800 is higher than 798, so
`SKILL.md` now states the rule in prose: map any present value to the first constant and take the
second with `orElse`. The difference is one run in eight, so it is thin evidence either way; the
main run of #183 shows whether `51` holds 100 on the prose text.

`docs/agents/evals.md` now counts `SKILL.md` examples in the overlap rule, so a hand comparison
with its examples covered the other main scenarios. `37` shares the `map`, `flatMap` to a parser
chain of step 2, but its task specifies a `server_port` lookup in a front-matter map that no
example shows. `45`, `55`, and `57` match only prose rules: bind once, `ifPresentOrElse` at a
side-effect boundary, and the empty guard of step 6, whose prompt boundary none of them has.

## Main on the prose constant-selection rule (2026-11-09)

The hosted checks of #183 ran on the final text of #181 (`SKILL.md` step 1 in prose, section 1a
of the examples in the employee domain). The skill was activated in every with-skill cell.

The skill review with `--threshold 100` scored 97 and 91 in two forced runs on this text whose
IDs weren't saved, then 100 in `01a1bea3-213c-7085-8b16-26ce85065c2c` and 95 in
`01a1bea5-2c74-7779-bf2b-545bdb7c2f5c`. A forced review of the released 1.0.4 text, which its
publish scored 100, rolled 97 the same day. One text scoring 91 and 100 is judge spread.

| Scenario | Baseline | With skill |
| --- | --- | --- |
| `37-implement-frontmatter-port` | 75 | 100 |
| `45-workflow-validation-cleanup` | 47 | 100 |
| `51-presence-selects-enum-value` | 39 | 100 |
| `55-side-effecting-ifpresentorelse-lookup` | 35 | 100 |
| `56-optional-helper-trigger-lifecycle-refactor` | 42 | 100 |
| `57-catalog-validation-bound-once` | 50 | 100 |

Run `01a1be6f-57e2-76dd-9fea-a9917e1ef0aa`: 288 without the skill against 600 with it, about 2.08x.
The 1.0.4 publish run `01a1be54-4f72-73a4-b2dd-3e87ebef0520` had scored 295 against 600 on the
released text. `37` scored 75 unaided this time. Its hosted baselines are now 60, 54, 59, 55, 100,
and 75, so it still fails unaided more often than not and stays, as decided above. The composition
check from java-functional-style-skill `a44d37f` scored all six 100 in
`01a1be6f-db00-7447-ae94-af3cbd3f3be2`; `37` activated only java-optionals there, and its isolated
rerun `01a1be81-04cb-7460-b3a1-0dad4305bf50` scored 100 with both skills activated.

`51`'s answer whatever the names. A prose-only rule is the step left if that still counts. The
runs above measured the old text; #183 tracks the hosted runs on the new one.

## Items reworded for the Sonnet 5.5 judge (2026-12-14)

Tessl's judge changed from Sonnet 4.6 to Sonnet 5.5, which takes points on open-ended items for
things no task forbids. Nine items in the six main scenarios now list their defects with fixed
deductions; names and weights are unchanged. `evals-reference/NUMBERING.md` has the evidence and
the method. The solutions of the November main run `01a1be6f-57e2-76dd-9fea-a9917e1ef0aa`,
regraded by Sonnet 5.5 on the new wording, twice without the skill and four times with it:

| Scenario | Without skill, hosted in November | Without skill, regraded | With skill, regraded |
| --- | --- | --- | --- |
| `37-implement-frontmatter-port` | 75 | 68, 70 | 100 in all four |
| `45-workflow-validation-cleanup` | 47 | 40, 40 | 100 in all four |
| `51-presence-selects-enum-value` | 39 | 41, 39 | 100 in all four |
| `55-side-effecting-ifpresentorelse-lookup` | 35 | 35, 35 | 100 in all four |
| `56-optional-helper-trigger-lifecycle-refactor` | 42 | 46, 45 | 100 in all four |
| `57-catalog-validation-bound-once` | 50 | 66, 66 | 100 in all four |

These are local regrades of one run, not a hosted benchmark. The next hosted main run decides the
published numbers.

## Main with the always-on rule (2026-12-14)

Hosted main runs of 2026-12-14, both arms, on the reworded checklists. The runtime text changed
between them, so each row says which one it ran on; `evals-reference/NUMBERING.md` explains the
rule file and its wordings. The skill was activated in every with-skill cell.

| Run | Runtime text | Without skill | With skill | Lift |
| --- | --- | --- | --- | --- |
| `01a27641-3bd2-70d8-97a2-501aefdecea7` | #181 and the rule, first wording | 271 | 600 | 2.21x |
| `01a2764d-f8bb-7411-805d-4ac7ccfbb8a6` | the same, step 2 trimmed | 260 | 587 | 2.26x |
| `01a27657-8935-77cd-bb87-fdd8a1dbade8` | the rule with its exceptions spelled out | 296 | 536 | 1.81x |
| `01a27660-af64-72e7-b4c3-d126adfda5cb` | the two-rule file | 280 | 600 | 2.14x |

Per scenario, without the skill and with it:

| Scenario | First wording | Step 2 trimmed | Exceptions spelled out | Two rules |
| --- | --- | --- | --- | --- |
| `37-implement-frontmatter-port` | 60, 100 | 52, 100 | 64, 100 | 60, 100 |
| `45-workflow-validation-cleanup` | 40, 100 | 33, 100 | 53, 92 | 40, 100 |
| `51-presence-selects-enum-value` | 28, 100 | 32, 87 | 36, 100 | 22, 100 |
| `55-side-effecting-ifpresentorelse-lookup` | 35, 100 | 35, 100 | 35, 100 | 35, 100 |
| `56-optional-helper-trigger-lifecycle-refactor` | 42, 100 | 42, 100 | 42, 44 | 57, 100 |
| `57-catalog-validation-bound-once` | 66, 100 | 66, 100 | 66, 100 | 66, 100 |

The 87 of `51` is the private helper that picks the enum, the shape that cost 2 points in one of
eight runs on 2026-11-09. The Sonnet 5.5 judge takes 9 points for the helper and 4 for a
condition that compares its result. `51`'s two items are not pinned, so the size of that
deduction is the judge's.

Step 2 of `SKILL.md` lost its sentence on what `map` and `flatMap` are for: the Tessl review
scored the text 97 with it twice (`01a27640-b172-74d8-b918-203fd7469c63`,
`01a27643-b259-755d-8650-1555d4c88b37`, the second forced) and 100 without it
(`01a27648-cdc6-73ee-84cf-01d3174892b6`). The final text, with the step 7 sentence on explaining
Java behavior, scored 100 in `01a2768a-bcc9-70f4-b16f-932378f38860`.

The main run on that final text, `01a2768c-dc7e-7075-b16e-2f6eb33ef4e3`, did not finish: 7 of its
12 cells failed in the solver with `unrecognized_model`, and Tessl's usage report showed
`blocked: true` at 5,080 credits while the run was under way. The cells that finished are `37`
(56 without, 100 with), `51` (28 without, 100 with) and `57` without the skill (66). The
published numbers stay those of the last complete run on a released text until a full main run
on the final text exists. #183 lists the commands.
