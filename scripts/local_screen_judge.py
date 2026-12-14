#!/usr/bin/env python3
"""Grade one local_screen.sh run against the scenario's criteria.json.

Writes assessment.json next to solver.json, shaped like one Tessl solution, and
prints the score with every item that lost points. Used by scripts/local_screen.sh;
can be rerun on its own to re-grade a run with another judge model:

    local_screen_judge.py <scenario-dir> <run-dir> [judge-model] [variant-label]

local_screen.sh passes all four; standalone runs default to haiku and "local".

The DeepSeek key named by DEEPSEEK_API_KEY_FILE (default ~/deepseek-api-key) is
replaced with [redacted] in everything sent to the judge. The judge sees the files the
agent wrote, as Tessl's judge does; set LOCAL_SCREEN_JUDGE_MESSAGE=1 to add the final
message.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

# Bump this when changing the grading instructions or scoring rules.
SCORER_VERSION = "1"
MAX_FILE_BYTES = 60000


def validate_grades(results, expected=None):
    if not isinstance(results, list) or not results:
        raise ValueError("a nonempty list of grades is required")
    if expected is not None and len(results) != len(expected):
        raise ValueError(f"expected {len(expected)} grades")
    names = set()
    for index, grade in enumerate(results, 1):
        if not isinstance(grade, dict):
            raise ValueError(f"invalid grade at position {index}")
        name = grade.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError(f"invalid criterion name at position {index}")
        names.add(name)
        maximum = grade.get("max_score")
        if type(maximum) not in (int, float) or not 0 < maximum < math.inf:
            raise ValueError(f"invalid max_score for criterion {index}")
        if expected is not None:
            criterion = expected[index - 1]
            if name != criterion["name"] or maximum != criterion["max_score"]:
                raise ValueError(f"wrong name or max_score for criterion {index}")
        score = grade.get("score")
        if type(score) not in (int, float) or not 0 <= score <= maximum:
            raise ValueError(f"invalid score for criterion {index}")
        if not isinstance(grade.get("reasoning"), str) or not grade["reasoning"].strip():
            raise ValueError(f"missing reasoning for criterion {index}")


def totals(results):
    earned = sum(Decimal(str(item["score"])) for item in results)
    maximum = sum(Decimal(str(item["max_score"])) for item in results)
    # Tessl truncates the float product, so 58/100 is 57.
    return earned, maximum, int(float(earned) / float(maximum) * 100)


def visible_file(path, work):
    # CLAUDE.md is the harness's copy of the rules bundle, not the agent's work.
    # A symlink could point at a file outside the work directory, so none is read.
    relative = path.relative_to(work)
    return (not path.is_symlink() and path.is_file() and path.suffix != ".class"
            and not {".claude", ".git"} & set(relative.parts) and relative != Path("CLAUDE.md"))


def graded_file(path, work):
    return visible_file(path, work) and path.stat().st_size <= MAX_FILE_BYTES


def summarize(out):
    groups = defaultdict(list)
    for path in sorted(out.glob("*/run-*/assessment.json")):
        try:
            saved = json.loads(path.read_text())
            if not isinstance(saved, dict) or not isinstance(saved.get("solverModel", {}), dict):
                raise ValueError("invalid assessment or model metadata")
            results = saved.get("assessmentResults")
            validate_grades(results)
            model = saved.get("solverModel", {})
            key = (path.parent.parent.name, model.get("status", "unverified"),
                   model.get("deepseek", "?"), model.get("tessl", "?"),
                   saved.get("judge", "unknown"), saved.get("scorerVersion", "legacy"))
            if not all(isinstance(field, str) for field in key):
                raise ValueError("invalid model or scorer metadata")
            groups[key].append(totals(results)[2])
        except (OSError, ValueError) as error:
            print(f"Skipping {path}: {error}", file=sys.stderr)
    for (name, status, local, hosted, judge, version), scores in groups.items():
        mean = str(sum(scores) / len(scores)).removesuffix(".0")
        print(f"{name}\tlocal {status}\t{local} vs {hosted}\tjudge={judge}\tscorer={version}"
              f"\truns={len(scores)}\tmean={mean}\tmin={min(scores)}\tmax={max(scores)}")


if sys.argv[1] == "--summary":
    summarize(Path(sys.argv[2]))
    sys.exit(0)

scenario_dir = Path(sys.argv[1]).resolve()
run_dir = Path(sys.argv[2]).resolve()
judge_model = sys.argv[3] if len(sys.argv) > 3 else "haiku"
variant = sys.argv[4] if len(sys.argv) > 4 else "local"
solver = json.loads((run_dir / "solver.json").read_text())
work = run_dir / "work"
key_file = Path(os.environ.get("DEEPSEEK_API_KEY_FILE", Path.home() / "deepseek-api-key"))
secret = key_file.read_text().strip() if key_file.is_file() else ""
files = []
for path in sorted(work.rglob("*")):
    if not graded_file(path, work):
        continue
    text = path.read_text(errors="replace").replace("\x00", "")
    if secret:
        text = text.replace(secret, "[redacted]")
    files.append(f"### {path.relative_to(work)}\n```\n{text}\n```")
artifacts = "\n\n".join(files) or "(no files written)"
# Tessl's judge grades only the files the agent wrote; it never sees the final message. Match
# that by default, and include the message only when LOCAL_SCREEN_JUDGE_MESSAGE=1.
include_message = os.environ.get("LOCAL_SCREEN_JUDGE_MESSAGE") == "1"
final_message = str(solver.get("result", "")) if include_message else "(not shown to the judge; grade the files)"
if secret:
    final_message = final_message.replace(secret, "[redacted]")
assessment_path = run_dir / "assessment.json"
if assessment_path.exists():
    previous = run_dir / f"assessment.previous-{uuid4().hex}.json"
    assessment_path.rename(previous)
    print(f"Saved the previous assessment in {previous}", file=sys.stderr)
criteria = json.loads((scenario_dir / "criteria.json").read_text())
task = (scenario_dir / "task.md").read_text()
items = criteria.get("checklist")
if not isinstance(items, list) or not items:
    sys.exit("criteria.json needs a nonempty checklist")
for index, item in enumerate(items, 1):
    if (not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip()
            or type(item.get("max_score")) is not int or item["max_score"] <= 0):
        sys.exit(f"criterion {index} needs a name and positive integer max_score")
checklist = json.dumps(items, indent=2)
prompt = f"""You are grading an AI coding agent's solution against a weighted checklist.
Score each checklist item from 0 to its max_score. Be strict: award full points only
when the description is clearly met by the artifacts. Partial credit is allowed.

## Task given to the agent
{task}

## Checklist
{checklist}

## Files the agent wrote
{artifacts}

## Agent's final message
{final_message}

Reply with only a JSON array, one object per checklist item in order:
[{{"name": "...", "score": <number>, "max_score": <number>, "reasoning": "<one sentence>"}}]
Inside "reasoning" use no double quotes; quote identifiers with backticks instead.
"""


def ask_judge() -> list:
    # The prompt goes on stdin: with a fixture and a copied template it can exceed the
    # per-argument size limit of execve. Tessl's judge sees only the task, the checklist and the
    # files, so the user's own CLAUDE.md, the project's, and auto-memory stay out: a personal
    # coding rule would otherwise grade the solution. The login still comes from the regular
    # config. An empty directory as cwd keeps the judge from reading anything beside the prompt.
    with tempfile.TemporaryDirectory() as judge_cwd:
        out = subprocess.run(
            ["claude", "-p", "--model", judge_model, "--output-format", "json",
             "--setting-sources", "local", "--settings", '{"autoMemoryEnabled": false}'],
            input=prompt, capture_output=True, text=True, cwd=judge_cwd, check=False,
        )
    if out.returncode != 0:
        sys.exit(f"judge failed: {out.stderr[-500:]}")
    response = json.loads(out.stdout)
    if not isinstance(response, dict) or not isinstance(response.get("result"), str) or response.get("is_error"):
        raise ValueError("missing judge result")
    text = response["result"].strip()
    if text.startswith("```"):
        opening, _, body = text.partition("\n")
        if opening.strip().lower() not in ("```", "```json") or not body.endswith("```"):
            raise ValueError("invalid JSON fence")
        text = body[:-3]
    results = json.loads(text)
    validate_grades(results, items)
    return [{key: grade[key] for key in ("name", "max_score", "score", "reasoning")} for grade in results]


def check_standalone_source():
    sidecar = scenario_dir / "criteria-meta.json"
    if not sidecar.exists():
        return False
    name = json.loads(sidecar.read_text())["metadata"].get("standalone_java17")
    if name is None:
        return False
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*\.java", name):
        sys.exit("Invalid standalone_java17 filename in criteria-meta.json")
    # Count copies before the size limit: an oversized duplicate still makes the name ambiguous.
    sources = [p for p in work.rglob(name) if visible_file(p, work)]
    if len(sources) != 1 or not graded_file(sources[0], work):
        sys.exit(f"Expected one standalone {name} of at most {MAX_FILE_BYTES} bytes. No grade recorded.")
    compiler = shutil.which("javac")
    if not compiler:
        sys.exit("Local compilation needs javac supporting --release 17. No grade recorded.")
    # Copy only the named source. Never run the submission or its build scripts.
    with tempfile.TemporaryDirectory() as directory:
        Path(directory, name).write_bytes(sources[0].read_bytes())
        try:
            result = subprocess.run(
                [compiler, "-J-Xmx256m", "--release", "17", "-proc:none", "-encoding", "UTF-8", name],
                cwd=directory, env={"PATH": os.environ["PATH"]}, timeout=30,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except (OSError, subprocess.TimeoutExpired):
            sys.exit("Local compiler unavailable or timed out. No grade recorded.")
        if result.returncode:
            sys.exit(f"javac --release 17 -proc:none failed on {name}. No grade recorded.")
    return True


compiled = check_standalone_source()
for attempt in range(2):
    try:
        results = ask_judge()
        break
    except ValueError as error:
        if attempt:
            sys.exit(f"invalid judge reply after two attempts: {error}")

assessment = {
    "variant": variant,
    "judge": judge_model,
    "scorerVersion": SCORER_VERSION + ("+javac17" if compiled else "") + ("+message" if include_message else ""),
    "assessmentResults": results,
}
model_file = run_dir / "solver-model.json"
if model_file.exists():
    assessment["solverModel"] = json.loads(model_file.read_text())
assessment_path.write_text(json.dumps(assessment, indent=2) + "\n")
earned, maximum, percent = totals(results)
status = assessment.get("solverModel", {}).get("status", "unverified")
print(f"[local {status}] {scenario_dir.name} {run_dir.name}: {earned}/{maximum} ({percent}%)")
for item in results:
    if item["score"] < item["max_score"]:
        print(f"  lost {item['name']}: {item['score']}/{item['max_score']} {item['reasoning']}")
