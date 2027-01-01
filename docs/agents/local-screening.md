# Local Screening With DeepSeek

## Scope

Screen changes locally before paying for a hosted run. Only hosted Tessl results
count toward release checks, benchmark claims and the registry score.

## Match the solver

Run `python3 scripts/check_screen_model.py` to compare the current Tessl default
with the revision behind DeepSeek's `deepseek-flash` alias. The screen runs this
check before spending credits. It needs the Tessl CLI and network access to
[DeepSeek's model table](https://api-docs.deepseek.com/quick_start/pricing/).

If the alias has moved to a newer revision in the same family, use
`LOCAL_SCREEN_ALLOW_NEWER=1` only with explicit approval for an approximate
screen. Record both revisions. Keep approximate results out of placement and
release decisions. If either revision is unknown, use hosted runs when available.
The summary groups each revision pair separately and labels older results
without model information as unverified.

## Match the judge

The solver writes the submission. A separate judge grades it. To reuse
the judge from a previous hosted run, save its JSON outside the checkout
and set `LOCAL_SCREEN_TESSL_RUN` to the absolute path.

```bash
tessl eval view "$run_id" --json > "$report_path"
export LOCAL_SCREEN_TESSL_RUN="$report_path"
python3 scripts/local_screen_judge.py --judge-model
```

The last command checks the selection without making a model call.
Tessl reports name the judge in each solution's `score` task under
`runMetadata`, as `recipe-runner-<model>`. The script reads that, or
`assessmentMetadata.scorerModel` where a report has it, and stops if it
cannot identify a single model or a scored solution lacks a judge ID.
A group's `id` is the solution ID of one of its runs, so the group and
that run share their judge records. Unscored runs are ignored.
Set `LOCAL_SCREEN_JUDGE` to override that selection.
Without either setting the default is `claude-sonnet-5-5`, the judge
observed in recent hosted runs. An explicit model argument when regrading
takes precedence over both settings.

Check the reported model in the summary. An alias, an unknown model or
a secondary call makes exact attribution harder. The screen summary
separates those records. Even the same judge can give different marks. The local
solver runs in restricted mode and receives the installed skill and rule
directly. Tessl supplies its own harness, activation instructions and grading
prompt.

To see which judges a saved report lists, run
`python3 scripts/local_screen_judge.py --hosted-judges <report>`.
The summary labels judge evidence as `reported`, `primary`, `different`, `unknown` or `unrecorded`.

## Replay a hosted run

`scripts/replay_hosted.py` downloads the scored solutions of one hosted
run, grades each with `scripts/local_screen_judge.py` and prints the
hosted and local scores side by side, with every item where the two
grades differ. Use it in two cases:

- Before changing a criterion. Edit `criteria.json`, then replay a run
  that used the old rubric to see how the edit grades real solutions.
  The report warns for each scenario whose checklist differs from the
  rubric stored in the run. A changed `context` gets its own warning.
  The local judge does not read `context`, so an edit to it alone
  leaves the judge prompt as it was. The report also warns when
  `task.md` differs from the hosted task, because the solutions
  answered the hosted one.
- After Tessl changes its judge model. Replay a run graded by the old
  judge with `--judge` set to the new one to see which items the new
  judge reads differently.

```bash
python3 scripts/replay_hosted.py "$run_id" --scenario 33-implement-command-sanitizer --repeats 3
```

The first argument is a run ID or a saved `tessl eval view --json`
report. The script finds each scenario by its folder name in `evals/`,
`evals-reference/` and `evals-regression/`. When the hosted path names
`evals-reference/` or `evals-regression/` and that suite has the
folder, it uses that one. `scripts/run_eval_suite.sh` stages every
suite under `evals/`, so that path names no suite. If two suites then
hold the same folder name, the script stops before grading and names
both. It looks for a folder only when the scenario has a run to grade
under the `--scenario` and `--arm` filters. When one replay grades the
same folder name from two suites, each line and warning names the
suite, and each suite gets its own summary line. Each run is staged in
`<arm>/<scenario>/run-N/` in the output directory, which
`scripts/local_screen.sh --summary` reads, or in
`<arm>/<suite>.<scenario>/run-N/` when two suites of the replay share
the folder name. Without
`--judge` the script uses the judge recorded for the solutions it
replays and ignores `LOCAL_SCREEN_JUDGE`. A grade that the requested
judge did not verifiably give is flagged on its line and left out of
the summary. A `primary` status is an estimate from usage totals. The
requested model accounts for at least about 90% of the usage, beside a
small helper call. The replay counts those grades with the `reported`
ones and says how many it counted.
The script replays only completed runs. `--arm baseline` or
`--arm skill` limits the replay to one arm (default `all`), and
`--jobs` sets how many grades run in parallel (default 4). `--repeats`
grades each solution several times and reports the largest spread. Output goes to
a new directory under the system temp dir unless `--out` names another
one outside the checkout. A run fetched by ID is saved there as
`report-<run-id>.json`. A reused `--out` stops the replay when a file
or directory it would write through, such as the saved report, the
`solutions` download cache or an arm folder, is a symlink. Use an
output directory for one replay at a time, and a separate one for each
of two replays whose suites hold a folder with the same name, because a
later replay adds its runs to the folder the earlier one staged.
A replay spends no Tessl credits. Every grade is one call to the judge
model on your Claude login, two when the first answer is malformed.

## Setup

1. Create an API key at <https://platform.deepseek.com/> and add credit. Check current
   [DeepSeek pricing](https://api-docs.deepseek.com/quick_start/pricing/)
   before a large batch. Judge usage is billed separately by your provider.
2. Store the key alone, with no comment line and no trailing text, in `~/deepseek-api-key` and
   make it private:

   ```bash
   chmod 600 ~/deepseek-api-key
   ```

   Set `DEEPSEEK_API_KEY_FILE` to use another path. The scripts read the file at run time. Never
   paste the key into a shell profile, a commit, a transcript, or an issue.
3. Put `claude`, `python3` and `tessl` on `PATH` for the model check and screen.
   Scenarios 33 and 50 also need `javac` for `standalone_java17`. Make sure `claude` is logged in with the
   account that will pay for the judge calls. The judge reads no user settings, so a login that
   lives only in `~/.claude/settings.json` (an `apiKeyHelper`, or an `env` block with
   `ANTHROPIC_API_KEY` or a provider's variables) does not reach it; export those variables in
   the shell instead. Check the judge selection before a batch.
4. Leave `CLAUDECODE` and every other Claude Code variable alone. The scripts isolate the solver
   with its own `CLAUDE_CONFIG_DIR` under the output directory, so the DeepSeek key never touches
   the regular Claude login and the regular login never leaks into the solver.

## Running

All commands run from the repository root. Output goes to `.local-screen/<mode>/<scenario>/run-N/`
(gitignored); set `LOCAL_SCREEN_OUT` to put it elsewhere, for example when comparing two skill
versions.

```bash
# baseline arm, no skill: the arm that decides suite placement
scripts/local_screen.sh -n 2 -p 4 evals-reference/<scenario>

# with the skill and the rule from the working tree installed in the work directory
scripts/local_screen.sh -m skill -n 2 -p 4 evals/*/ evals-reference/*/

# more runs for a scenario whose two runs disagree
scripts/local_screen.sh -n 4 -s 3 evals-reference/<scenario>     # runs 3 to 6

# Each group shows the run count, mean, min and max, plus solver revision, judge,
# scorer version, reported judge, judge-status and models.
scripts/local_screen.sh --summary
scripts/local_screen.sh --summary -m skill
```

What one run does:

1. Creates an empty work directory and passes the scenario's `task.md` as the prompt. Skill mode
   also copies `skills/java-optionals` into `.claude/skills/` of that directory, writes
   `rules/*.md` into its `CLAUDE.md` (Claude Code reads its standing instructions there, as it
   reads the rule Tessl installs from `rules/`), and prefixes the prompt with one line asking the
   agent to use the skill. Baseline mode gets neither. An existing run directory is never deleted;
   rerun with `-s` and new run numbers.
2. Runs `claude -p --model deepseek-flash` with `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic`
   and the key from the file, `--max-turns 40`, a 15-minute timeout, JSON output saved as
   `solver.json`. The exit status goes in `solver.exit`. A nonzero exit,
   an interrupted attempt or an error response skips grading. Retry
   with a new run number via `-s`. The solver runs with `--restricted --permission-mode acceptEdits
   --permission-prompts none`: it has no Bash or web tool, its file tools cannot leave the work
   directory, and anything that would ask for permission is denied. A scenario prompt from an
   untrusted contribution therefore cannot read the key file or any other host file through the
   agent; the key reaches only the DeepSeek API call. The agent itself cannot compile code.
3. For tasks that request one complete Java 17 source file, set
   `metadata.standalone_java17` in `criteria-meta.json` to the requested
   filename. Scenarios 33 and 50 use this local check. The judge script
   copies just that file into an empty directory and runs
   `javac --release 17 -proc:none` with a 30-second timeout. Install a
   compatible JDK on the host. Missing, ambiguous or oversized source
   files and compiler failures stop grading. The script never runs the
   generated class. Successful checks add `+javac17` to the scorer version.
   Leave this field out for snippets and projects with dependencies.
4. Calls `scripts/local_screen_judge.py`, which sends the task, the checklist from `criteria.json`,
   the files the agent wrote (skipping symlinks, `.class` files, `.git/`, `.claude/`, the
   top-level `CLAUDE.md` that holds the rule, and files over 60,000 bytes, with the API key
   redacted if the agent copied it anywhere) to the judge. The judge runs from an empty directory
   with `--setting-sources local` and auto-memory off, so your own `CLAUDE.md`, the project's, and
   your saved memories stay out of the grading, as they stay out of Tessl's; it still uses your
   regular Claude login. It saves the item scores as `assessment.json` in the same shape as one
   Tessl solution, with the percentage in `score`. The agent's final message is left out, because
   Tessl's judge grades only the files: a task that asks for an explanation is only satisfied by
   an explanation in a file. Set `LOCAL_SCREEN_JUDGE_MESSAGE=1` to include the message when
   comparing with an older run. The console shows the total and one `lost` line per item that lost
   points, with the judge's reason.

## Check the local score

The judge must return one score and a reason per criterion in checklist order.
The script verifies names and maximum points, rejects scores outside the
allowed range and retries one malformed response. A second failure leaves
the run ungraded. Each percentage drops the fractional part, as in the
hosted 79/80 result of 98%. The mean averages those integer scores.

The summary groups by solver revision, judge and scorer version. Older
assessments appear under `legacy`. Keep a fresh output directory for each
change to the task or grading criteria. To grade saved work again, copy the
run directory and pass the copy to the judge. Right after the solver
check, before it selects the judge or reads the key, the agent's files,
the task or the criteria, the script saves the previous grade as
`assessment.previous-<id>.json`. Only `assessment.json` counts in
summaries, so a failed regrade cannot count the old score. The solver output stays intact. Failed attempts stay out of
summaries, even if a grade exists. Older runs without `solver.exit`
still support offline grading with an empty JSON object in `solver.json`.
Summaries accept older exports containing just the assessment.

```sh
python3 scripts/local_screen_judge.py "$scenario" "$copied_run" "$judge" skill
```

A local 100 still needs a hosted check. The local judge and Tessl can
disagree about the same implementation, even when both grade the same
task and checklist. Use a small number of parallel runs and check memory
and load before increasing it.

## Reading The Output

Place scenarios by the baseline arm:

| Baseline over the runs | Placement |
| --- | --- |
| 98 to 100 in every run | `evals-regression/` |
| at least 30 points under 100 | `evals/` candidate, once the skill arm reaches 100 (the repo's with-context rule) |
| anything else | `evals-reference/` |

Rerun a scenario four to six times before trusting a mean when two runs differ by more than ten
points; several scenarios are bimodal (the solver either writes the pipeline or writes a loop).
Read the `lost` lines, not only the totals: they say what the solver did, which is the raw material
for both scenario fixes and skill fixes.

Keep the explicit-invocation finding in mind. On this solver, a prompt that names the skill
primes the code shape the skill teaches even without the skill, so an explicit variant of a
failing natural scenario can score far higher unaided. Screen an explicit scenario in its explicit
form; do not infer its baseline from a natural variant.

Record local numbers in the suite's `NUMBERING.md` as local screening results, with run counts
and ranges. Do not present them as hosted evidence anywhere.

## Tuning The Skill Against It

1. Run the skill arm over `evals/` and `evals-reference/` and collect every `lost` line.
2. For each loss, decide whether the skill is missing a rule or the scenario is unfair. A rule
   goes into the skill only when it is one the maintainer wants in every project, written in the
   skill's own words. Never copy a checklist description, a scenario's type or method names, or a
   scenario-specific hint into the skill; that is cheating, and it also stops working on the next
   scenario of the same kind.
3. Change the skill, then rerun the skill arm with `-n 3` on the scenarios that lost points and on
   a sample of regression scenarios, with `LOCAL_SCREEN_OUT` pointing to a fresh directory so the
   two versions can be compared side by side.
4. Repeat the baseline when the task, criteria or solver revision changes. For a
   matched comparison, replace approximate or unverified baselines with fresh runs.
5. When every main scenario scores 100 with the skill locally, run the main suite on Tessl with
   both variants (`scripts/run_eval_suite.sh main`) as the hosted confirmation, and follow
   [Evals](evals.md) for what the hosted result must show before a release.
   The loop runs first only when the user chose a local screen or Tessl blocks hosted runs (see
   [Local Baseline Screening](evals.md#local-baseline-screening)); while Tessl blocks them, this
   hosted confirmation is still owed.

## References

- [Evals](evals.md)
- [Workflow](workflow.md)
