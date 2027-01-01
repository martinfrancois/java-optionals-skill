#!/usr/bin/env python3
"""Validate local Tessl scenario evals.

This is a repository guardrail, not a replacement for official Tessl lint or hosted evals.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ANSWER_KEY_MARKERS = (
    "Eval Cases",
    "Eval Scoring Rubric",
    "Scoring Rubric",
    "Expected:",
    "Rejected:",
    "hosted run",
    "run id",
    "scenario inventory",
    "baseline score",
    "uplift",
    "answer key",
)
COMPILE_WORDS = ("compile", "compiles", "coherent", "artifact", "creates")
BEHAVIOR_WORDS = (
    "behavior",
    "preserve",
    "exact",
    "return",
    "returns",
    "exception",
    "prompt",
    "output",
    "order",
    "lazy",
    "laziness",
    "side effect",
    "fallback",
    "parse",
    "redact",
)
CRITERION_CATEGORIES = {"safety", "optional_quality", "maintainability"}
EVIDENCE_TYPES = {"ordinary_lift", "solved_regression", "skill_context_dependent"}
INTERNAL_LABEL_ALLOW_PATTERNS = (
    r"\bdo not deduct\b.{0,120}\b(?:hard[- ]stop|checklist|scan|marker|skill)\b",
    r"\baward full credit\b.{0,120}\b(?:hard[- ]stop|checklist|scan|marker|skill)\b",
    r"\ballow(?:s|ed)?\b.{0,120}\b(?:hard[- ]stop|checklist|scan|marker|skill)\b",
    r"\bbrief(?:ly)? uses\b.{0,120}\b(?:hard[- ]stop|checklist|scan|marker|skill)\b",
)
EXPLICIT_INVOCATION_PATTERNS = (
    r"\$java-optionals\b",
    r"(?:^|\s)/java-optionals\b",
    r"\buse\s+java-optionals\b",
    r"\buse\s+the\s+java-optionals\s+skill\b",
    r"\bjava-optionals\s+skill\b",
)
# Java keywords, JDK and Optional API names, and generic words such as message: every Java
# scenario shares them with the references, so counting them would flag all of them.
JAVA_VOCABULARY_IDENTIFIERS = {
    "abstractmap",
    "api",
    "arraylist",
    "bigdecimal",
    "boolean",
    "catch",
    "class",
    "collectors",
    "comparator",
    "comparing",
    "completablefuture",
    "consumer",
    "double",
    "else",
    "empty",
    "enum",
    "equals",
    "exception",
    "false",
    "filter",
    "final",
    "findany",
    "findfirst",
    "flatmap",
    "function",
    "gatherers",
    "getasdouble",
    "getasint",
    "getaslong",
    "hashmap",
    "ifpresent",
    "ifpresentorelse",
    "illegalargumentexception",
    "illegalstateexception",
    "import",
    "instant",
    "int",
    "integer",
    "interface",
    "intoptional",
    "ioexception",
    "isblank",
    "isbound",
    "isempty",
    "ispresent",
    "java",
    "list",
    "long",
    "longoptional",
    "map",
    "message",
    "new",
    "newinstance",
    "nosuchelementexception",
    "null",
    "object",
    "objects",
    "ofnullable",
    "optional",
    "optionaldouble",
    "optionalint",
    "optionallong",
    "orelse",
    "orelseget",
    "orelsethrow",
    "override",
    "package",
    "parallel",
    "paralleloptional",
    "path",
    "predicate",
    "private",
    "public",
    "record",
    "return",
    "runtimeexception",
    "scopedvalue",
    "set",
    "simpleimmutableentry",
    "sorted",
    "static",
    "stream",
    "streams",
    "string",
    "supplier",
    "system",
    "this",
    "throw",
    "throws",
    "tolist",
    "total",
    "true",
    "uncheckedioexception",
    "unsupportedoperationexception",
    "util",
    "value",
    "var",
    "void",
}
SCENARIO_REFERENCE_FILES = (
    Path("README.md"),
    Path("CONTRIBUTING.md"),
    Path(".github/pull_request_template.md"),
    Path("evals/NUMBERING.md"),
    Path("evals-reference/NUMBERING.md"),
    Path("evals-regression/NUMBERING.md"),
    Path("evals-regression/README.md"),
)
SCENARIO_REFERENCE_DIRS = (Path("docs"),)
AGENT_DOC_FORBIDDEN_EXTERNAL_HISTORY_PATTERNS = (
    re.compile(r"\bissue\s+#?\d+\b", re.IGNORECASE),
    re.compile(r"\bpr\s+#?\d+\b", re.IGNORECASE),
    re.compile(r"https://github\.com/[^)\s]+/(?:issues|pull)/\d+", re.IGNORECASE),
    re.compile(r"\b019e[a-f0-9-]{20,}\b", re.IGNORECASE),
)


def error(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def scenario_dirs(paths: list[Path]) -> list[Path]:
    dirs: list[Path] = []
    for path in paths:
        if path.is_file() and path.name == "criteria.json":
            dirs.append(path.parent)
        elif path.is_dir():
            if (path / "criteria.json").is_file():
                dirs.append(path)
            else:
                children = sorted(child for child in path.iterdir() if child.is_dir())
                dirs.extend(children)
        else:
            raise FileNotFoundError(path)
    return sorted(dict.fromkeys(dirs))


def load_json(path: Path) -> tuple[dict[str, Any] | None, list[str]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, [f"{path}: invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return None, [f"{path}: criteria root must be an object"]
    return data, []


SIDECAR_NAME = "criteria-meta.json"


def load_criteria(criteria_file: Path) -> tuple[dict[str, Any] | None, list[str]]:
    """Load criteria.json and merge the repository metadata kept in criteria-meta.json.

    Tessl's schema for criteria.json is context, type, and checklist items with name,
    description, and max_score. Everything this repository adds (invocation, task type,
    evidence type, selection notes, per-item categories) lives in criteria-meta.json next to
    it, so `tessl eval lint` stays clean. The merged view is what every validator reads.
    """
    data, failures = load_json(criteria_file)
    if data is None:
        return None, failures
    if "metadata" in data:
        failures.append(f"{criteria_file}: move the metadata object to {SIDECAR_NAME}")
    checklist = data.get("checklist")
    items = [item for item in checklist if isinstance(item, dict)] if isinstance(checklist, list) else []
    if any("category" in item for item in items):
        failures.append(f"{criteria_file}: move checklist categories to {SIDECAR_NAME}")
    sidecar_file = criteria_file.with_name(SIDECAR_NAME)
    if not sidecar_file.is_file():
        failures.append(f"{sidecar_file}: missing; it must carry metadata and categories")
        data.setdefault("metadata", {})
        return data, failures
    sidecar, sidecar_failures = load_json(sidecar_file)
    failures.extend(sidecar_failures)
    if sidecar is None:
        data.setdefault("metadata", {})
        return data, failures
    unknown = sorted(set(sidecar) - {"metadata", "categories"})
    if unknown:
        failures.append(f"{sidecar_file}: unknown keys {unknown}; use metadata and categories")
    metadata = sidecar.get("metadata")
    if not isinstance(metadata, dict):
        failures.append(f"{sidecar_file}: metadata must be an object")
        metadata = {}
    categories = sidecar.get("categories")
    if not isinstance(categories, dict):
        failures.append(f"{sidecar_file}: categories must map checklist names to categories")
        categories = {}
    names = {str(item.get("name")) for item in items}
    for name in sorted(set(categories) - names):
        failures.append(f"{sidecar_file}: category for unknown checklist item {name!r}")
    for item in items:
        category = categories.get(str(item.get("name")))
        if category is None:
            failures.append(f"{sidecar_file}: no category for checklist item {item.get('name')!r}")
        else:
            item["category"] = category
    data["metadata"] = metadata
    return data, failures


def count_invocations(scenarios: list[Path]) -> dict[str, int]:
    """Tally metadata.invocation over scenarios; unreadable criteria count as neither."""
    counts = {"natural": 0, "explicit": 0}
    for scenario in scenarios:
        criteria = scenario / "criteria.json"
        if not criteria.exists():
            continue
        data, _ = load_criteria(criteria)
        if data and isinstance(data.get("metadata"), dict):
            invocation = data["metadata"].get("invocation")
            if invocation in counts:
                counts[invocation] += 1
    return counts


def invocation_from_task(task_text: str) -> bool:
    return any(re.search(pattern, task_text, re.IGNORECASE) for pattern in EXPLICIT_INVOCATION_PATTERNS)


def text_of(item: dict[str, Any]) -> str:
    return f"{item.get('name', '')} {item.get('description', '')}".lower()


def normalized_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def normalized_text(text: str) -> str:
    return " ".join(normalized_words(text))


def ngrams(words: list[str], size: int) -> set[tuple[str, ...]]:
    if len(words) < size:
        return set()
    return {tuple(words[index : index + size]) for index in range(len(words) - size + 1)}


def code_like_text(text: str) -> str:
    chunks = re.findall(r"```(?:[A-Za-z0-9_-]+)?\n(.*?)```", text, flags=re.DOTALL)
    chunks.extend(re.findall(r"`([^`\n]+)`", text))
    return "\n".join(chunks)


def task_similarity(left: str, right: str) -> float:
    left_words = normalized_words(left)
    right_words = normalized_words(right)
    left_text = " ".join(left_words)
    right_text = " ".join(right_words)
    if not left_text or not right_text:
        return 0.0
    exact_ratio = 1.0 if left_text == right_text else 0.0
    left_grams = ngrams(left_words, 8)
    right_grams = ngrams(right_words, 8)
    if not left_grams or not right_grams:
        return exact_ratio
    overlap = len(left_grams & right_grams) / min(len(left_grams), len(right_grams))
    return max(exact_ratio, overlap)


def domain_identifiers(text: str) -> set[str]:
    return code_identifiers(code_like_text(text))


def code_identifiers(code: str) -> set[str]:
    identifiers = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", code))
    result: set[str] = set()
    for identifier in identifiers:
        lowered = identifier.lower()
        if lowered in JAVA_VOCABULARY_IDENTIFIERS or len(identifier) < 4:
            continue
        if identifier.isupper() and len(identifier) <= 6:
            continue
        result.add(identifier)
    return result


def is_skill_context_dependent_text(text: str) -> bool:
    lowered = text.lower()
    context_terms = (
        "skill bundle",
        "skill package",
        "skill-provided",
        "skill-only context",
        "agent instructions",
        "from the skill",
        "from the skill bundle",
        "bundled reference",
        "bundled reference text",
        "exact skill-provided text",
        "exact wording",
        "exact text",
        "exact scan",
        "exact scan header",
        "exact checklist",
        "exact procedure",
        "exact command",
        "scan command from the skill",
        "hard-stop rg scan command",
    )
    required_terms = (
        "exact",
        "skill-provided",
        "skill-only context",
        "skill package",
        "agent instructions",
        "from the skill",
        "bundled reference",
    )
    return any(term in lowered for term in context_terms) and any(
        term in lowered for term in required_terms
    )


def validate_scenario(scenario: Path, main_eval_root: Path | None) -> list[str]:
    failures: list[str] = []
    task_file = scenario / "task.md"
    criteria_file = scenario / "criteria.json"
    capability_file = scenario / "capability.txt"

    if not task_file.is_file():
        failures.append(f"{scenario}: missing task.md")
    if not criteria_file.is_file():
        failures.append(f"{scenario}: missing criteria.json")
    if not capability_file.is_file():
        failures.append(f"{scenario}: missing capability.txt")
    elif not capability_file.read_text(encoding="utf-8").strip():
        failures.append(f"{capability_file}: capability must be non-empty")

    if not criteria_file.is_file():
        return failures

    data, json_failures = load_criteria(criteria_file)
    failures.extend(json_failures)
    if data is None:
        return failures

    if data.get("type") != "weighted_checklist":
        failures.append(f"{criteria_file}: type must be weighted_checklist")
    context = data.get("context")
    if (
        scenario.parent.name in {"evals-reference", "evals-regression"}
        and isinstance(context, str)
        and context.startswith("Main eval")
    ):
        failures.append(f"{criteria_file}: reference/regression scenario context must not start with 'Main eval'")

    checklist = data.get("checklist")
    if not isinstance(checklist, list) or not checklist:
        failures.append(f"{criteria_file}: checklist must be a non-empty array")
        checklist = []

    is_main_eval = main_eval_root is not None and scenario.parent.resolve() == main_eval_root.resolve()
    names: set[str] = set()
    total_score = 0
    compile_score = 0
    behavior_score = 0
    category_scores = {category: 0 for category in CRITERION_CATEGORIES}
    for index, item in enumerate(checklist, start=1):
        if not isinstance(item, dict):
            failures.append(f"{criteria_file}: checklist item {index} must be an object")
            continue
        name = item.get("name")
        description = item.get("description")
        max_score = item.get("max_score")
        if not isinstance(name, str) or not name.strip():
            failures.append(f"{criteria_file}: checklist item {index} needs a non-empty name")
            name = f"<item {index}>"
        if name in names:
            failures.append(f"{criteria_file}: duplicate criterion name: {name}")
        names.add(str(name))
        if not isinstance(description, str) or not description.strip():
            failures.append(f"{criteria_file}: checklist item {index} needs a non-empty description")
        if type(max_score) is not int or max_score <= 0:
            failures.append(f"{criteria_file}: checklist item {index} needs a positive integer max_score")
            max_score = 0
        category = item.get("category")
        if category is not None and category not in CRITERION_CATEGORIES:
            failures.append(
                f"{criteria_file}: checklist item {index} has unsupported category {category!r}; "
                f"use one of {sorted(CRITERION_CATEGORIES)}"
            )
        if is_main_eval and category not in CRITERION_CATEGORIES:
            failures.append(
                f"{criteria_file}: main eval checklist item {index} needs category "
                f"safety, optional_quality, or maintainability"
            )
        total_score += max_score
        if category in category_scores:
            category_scores[category] += max_score
        haystack = text_of(item)
        if any(word in haystack for word in COMPILE_WORDS):
            compile_score += max_score
        if any(word in haystack for word in BEHAVIOR_WORDS):
            behavior_score += max_score

    task_text = task_file.read_text(encoding="utf-8") if task_file.is_file() else ""
    metadata = data.get("metadata")
    if not isinstance(metadata, dict):
        failures.append(f"{criteria_file}: missing metadata object")
        metadata = {}
    invocation = metadata.get("invocation")
    task_type = metadata.get("task_type")
    evidence_type = metadata.get("evidence_type")
    if invocation not in {"natural", "explicit"}:
        failures.append(f"{criteria_file}: metadata.invocation must be natural or explicit")
    if task_type not in {"implementation", "cleanup", "review"}:
        failures.append(f"{criteria_file}: metadata.task_type must be implementation, cleanup, or review")
    if evidence_type is not None and evidence_type not in EVIDENCE_TYPES:
        failures.append(
            f"{criteria_file}: metadata.evidence_type must be one of {sorted(EVIDENCE_TYPES)}"
        )
    if scenario.parent.name == "evals-regression" and evidence_type not in {
        "solved_regression",
        "skill_context_dependent",
    }:
        failures.append(
            f"{criteria_file}: regression scenarios must set metadata.evidence_type to "
            "solved_regression or skill_context_dependent"
        )
    scenario_text = f"{scenario.name}\n{task_text}\n{json.dumps(data, sort_keys=True)}"
    detected_skill_context = is_skill_context_dependent_text(scenario_text)
    if evidence_type == "skill_context_dependent" and scenario.parent.name != "evals-regression":
        failures.append(
            f"{criteria_file}: metadata.evidence_type=skill_context_dependent must live in evals-regression"
        )
    if evidence_type == "solved_regression" and scenario.parent.name != "evals-regression":
        failures.append(
            f"{criteria_file}: metadata.evidence_type=solved_regression must live in evals-regression"
        )
    if evidence_type == "ordinary_lift" and scenario.parent.name == "evals-regression":
        failures.append(
            f"{criteria_file}: metadata.evidence_type=ordinary_lift must live in evals or evals-reference"
        )
    if evidence_type != "skill_context_dependent" and detected_skill_context:
        failures.append(
            f"{criteria_file}: scenario appears skill-context-dependent; set "
            "metadata.evidence_type to skill_context_dependent and keep it in evals-regression"
        )
    if evidence_type != "skill_context_dependent" and task_type == "review":
        for index, item in enumerate(checklist, start=1):
            if not isinstance(item, dict):
                continue
            criterion_text = text_of(item)
            if any(re.search(pattern, criterion_text) for pattern in INTERNAL_LABEL_ALLOW_PATTERNS):
                failures.append(
                    f"{criteria_file}: checklist item {index} appears to allow internal workflow "
                    "labels in ordinary review output; prohibit them or move the scenario to "
                    "skill-context-dependent regression if exact workflow wording is required"
                )

    if task_text and not re.search(r"\bAssume Java\s+\d+\b", task_text):
        failures.append(f"{task_file}: task must state the Java version to assume, e.g. 'Assume Java 17.'")
    has_explicit_invocation = invocation_from_task(task_text)
    if invocation == "natural" and has_explicit_invocation:
        failures.append(f"{task_file}: natural scenario explicitly invokes the skill")
    if invocation == "explicit" and not has_explicit_invocation:
        failures.append(f"{criteria_file}: explicit scenario task does not invoke the skill")

    if is_main_eval and task_type == "implementation":
        if compile_score <= 0:
            failures.append(f"{criteria_file}: main eval implementation scenario needs compile/artifact criteria")
        if behavior_score <= 0:
            failures.append(f"{criteria_file}: main eval implementation scenario needs behavior criteria")
        if category_scores["optional_quality"] <= 0:
            failures.append(f"{criteria_file}: main eval implementation scenario needs optional_quality criteria")
    elif is_main_eval and task_type == "cleanup" and category_scores["optional_quality"] <= 0:
        failures.append(f"{criteria_file}: main eval cleanup scenario needs optional_quality criteria")

    if "optionalint" in task_text.lower() or "optionalint" in str(data).lower():
        primitive_text = (task_text + json.dumps(data)).lower()
        if "getasint" not in primitive_text and "ifpresent" not in primitive_text:
            failures.append(f"{criteria_file}: OptionalInt scenario should mention primitive accessors or terminals")

    return failures


def validate_cross_suite_duplicates(dirs: list[Path]) -> list[str]:
    failures: list[str] = []
    active = [scenario for scenario in dirs if scenario.parent.name == "evals"]
    reference = [
        scenario
        for scenario in dirs
        if scenario.parent.name in {"evals-reference", "evals-regression"}
    ]
    for active_scenario in active:
        if not (active_scenario / "task.md").is_file():
            continue
        active_task = (active_scenario / "task.md").read_text(encoding="utf-8")
        for reference_scenario in reference:
            if not (reference_scenario / "task.md").is_file():
                continue
            reference_task = (reference_scenario / "task.md").read_text(encoding="utf-8")
            similarity = task_similarity(active_task, reference_task)
            if similarity >= 0.85:
                failures.append(
                    f"{active_scenario}: task.md is too similar to {reference_scenario} "
                    f"(normalized task overlap {similarity:.2f})"
                )
    return failures


RUNTIME_REFERENCES_ROOT = Path("skills/java-optionals/references")
# Tessl installs rules/ into the agent's standing instructions, so the skill arm always reads it.
RUNTIME_RULES_ROOT = Path("rules")
RUNTIME_OVERLAP_SUITES = {"evals", "evals-reference"}
RUNTIME_OVERLAP_RUN_WORDS = 8
RUNTIME_OVERLAP_MIN_IDENTIFIERS = 4
RUNTIME_OVERLAP_MIN_RUNS = 3
# Every example and starting file opens with the same imports, which say nothing about the answer.
JAVA_HEADER_LINE = re.compile(r"(?m)^[ \t]*(?:import|package)[ \t].*$")


@dataclass(frozen=True)
class RuntimeReferenceOverlap:
    scenario: Path
    shared_identifiers: list[str]
    shared_runs: int
    rationale: str

    def severity(self) -> str | None:
        """Return "error", "warning", or None; main fails, reference only warns, a rationale silences both."""
        if self.rationale:
            return None
        flagged = (
            len(self.shared_identifiers) >= RUNTIME_OVERLAP_MIN_IDENTIFIERS
            or self.shared_runs >= RUNTIME_OVERLAP_MIN_RUNS
        )
        near = len(self.shared_identifiers) >= RUNTIME_OVERLAP_MIN_IDENTIFIERS - 1 or self.shared_runs >= 1
        suite = self.scenario.parent.name
        if suite == "evals" and flagged:
            return "error"
        if (suite == "evals-reference" and flagged) or (suite == "evals" and near):
            return "warning"
        return None

    def describe(self) -> str:
        return (
            f"{len(self.shared_identifiers)} shared identifiers "
            f"({', '.join(self.shared_identifiers[:12]) or 'none'}), "
            f"{self.shared_runs} shared {RUNTIME_OVERLAP_RUN_WORDS}-word runs"
        )


def runtime_reference_files() -> list[Path]:
    return sorted(RUNTIME_REFERENCES_ROOT.glob("*.md")) + sorted(RUNTIME_RULES_ROOT.glob("*.md"))


def java_text_without_headers(paths: list[Path]) -> str:
    return JAVA_HEADER_LINE.sub("", "\n".join(path.read_text(encoding="utf-8") for path in paths))


def runtime_reference_overlaps(dirs: list[Path]) -> list[RuntimeReferenceOverlap]:
    """Measure how much of each main and reference scenario the runtime references already contain.

    The solver sees task.md and any Java files shipped with the scenario, so those are compared
    against the references and the always-on rule after import and package lines are removed.
    Regression scenarios may overlap and are skipped, as are scenarios that only make sense with
    skill context.
    """
    runtime_files = runtime_reference_files()
    if not runtime_files:
        return []
    runtime_text = java_text_without_headers(runtime_files)
    runtime_identifiers = domain_identifiers(runtime_text)
    runtime_runs = ngrams(normalized_words(runtime_text), RUNTIME_OVERLAP_RUN_WORDS)

    overlaps: list[RuntimeReferenceOverlap] = []
    for scenario in dirs:
        task_file = scenario / "task.md"
        if scenario.parent.name not in RUNTIME_OVERLAP_SUITES or not task_file.is_file():
            continue
        task_text = java_text_without_headers([task_file])
        if is_skill_context_dependent_text(f"{scenario.name}\n{task_text}"):
            continue
        java_text = java_text_without_headers(sorted(scenario.rglob("*.java")))
        identifiers = (domain_identifiers(task_text) | code_identifiers(java_text)) & runtime_identifiers
        runs = ngrams(normalized_words(f"{task_text}\n{java_text}"), RUNTIME_OVERLAP_RUN_WORDS) & runtime_runs
        data, _ = load_criteria(scenario / "criteria.json")
        metadata = data.get("metadata") if data else None
        rationale = metadata.get("runtime_reference_overlap_rationale") if isinstance(metadata, dict) else None
        overlaps.append(
            RuntimeReferenceOverlap(
                scenario=scenario,
                shared_identifiers=sorted(identifiers),
                shared_runs=len(runs),
                rationale=rationale.strip() if isinstance(rationale, str) else "",
            )
        )
    return overlaps


def validate_runtime_reference_overlap(overlaps: list[RuntimeReferenceOverlap]) -> list[str]:
    return [
        f"{overlap.scenario}: task.md overlaps runtime references too closely ({overlap.describe()}); "
        "move the example out of the references or record runtime_reference_overlap_rationale "
        "in criteria-meta.json"
        for overlap in overlaps
        if overlap.severity() == "error"
    ]


def runtime_reference_overlap_warnings(overlaps: list[RuntimeReferenceOverlap]) -> list[str]:
    return [
        f"{overlap.scenario}: task.md is close to runtime references ({overlap.describe()}); "
        "record runtime_reference_overlap_rationale before it counts as main evidence"
        for overlap in overlaps
        if overlap.severity() == "warning"
    ]


def validate_scenario_path_references() -> list[str]:
    failures: list[str] = []
    files = [path for path in SCENARIO_REFERENCE_FILES if path.exists()]
    for directory in SCENARIO_REFERENCE_DIRS:
        if directory.exists():
            files.extend(sorted(directory.rglob("*.md")))

    pattern = re.compile(r"`?((?:evals|evals-reference|evals-regression)/[A-Za-z0-9_.\-/]+)`?")
    for path in files:
        text = path.read_text(encoding="utf-8")
        for match in pattern.finditer(text):
            candidate = match.group(1).rstrip(".,);:")
            if "*" in candidate:
                continue
            if not Path(candidate).exists():
                failures.append(f"{path}: stale scenario path reference {candidate!r}")
    return failures


def validate_runtime_references() -> list[str]:
    failures: list[str] = []
    for path in runtime_reference_files():
        text = path.read_text(encoding="utf-8")
        for marker in ANSWER_KEY_MARKERS:
            if marker.lower() in text.lower():
                failures.append(f"{path}: runtime reference contains answer-key marker {marker!r}")
    if Path("skills/java-optionals/evals/evals.json").exists():
        failures.append("skills/java-optionals/evals/evals.json: stale runtime-adjacent legacy eval file")
    return failures


def validate_agent_docs_self_contained() -> list[str]:
    failures: list[str] = []
    root = Path("docs/agents")
    if not root.exists():
        return failures
    for path in sorted(root.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for pattern in AGENT_DOC_FORBIDDEN_EXTERNAL_HISTORY_PATTERNS:
            match = pattern.search(text)
            if match:
                failures.append(
                    f"{path}: docs/agents must be self-contained; remove external history "
                    f"reference {match.group(0)!r}"
                )
    return failures


def validate_numbering(root: Path) -> list[str]:
    failures: list[str] = []
    if not root.exists():
        return failures
    numbers: dict[int, str] = {}
    documented_gap = root / "NUMBERING.md"
    for scenario in sorted(child for child in root.iterdir() if child.is_dir()):
        match = re.match(r"^(\d+)-", scenario.name)
        if not match:
            continue
        number = int(match.group(1))
        if number in numbers:
            failures.append(f"{root}: duplicate scenario number {number:02d}: {numbers[number]}, {scenario.name}")
        numbers[number] = scenario.name
    if numbers and not documented_gap.exists():
        all_numbers = sorted(numbers)
        expected = set(range(all_numbers[0], all_numbers[-1] + 1))
        missing = sorted(expected - set(all_numbers))
        if missing:
            failures.append(f"{root}: numbering gap(s) {missing}; add NUMBERING.md if intentional")
    return failures


def main() -> int:
    if len(sys.argv) < 2:
        return error("usage: validate_eval_criteria.py <eval-directory-or-criteria.json> [...]")

    paths = [Path(arg) for arg in sys.argv[1:]]
    try:
        dirs = scenario_dirs(paths)
    except FileNotFoundError as exc:
        return error(f"path not found: {exc.filename}")
    if not dirs:
        return error("no scenario directories found")

    main_eval_root = Path("evals") if Path("evals").exists() else None
    failures: list[str] = []
    for scenario in dirs:
        failures.extend(validate_scenario(scenario, main_eval_root))
    invocations = count_invocations(dirs)

    if main_eval_root and any(path.resolve() == main_eval_root.resolve() for path in paths if path.exists()):
        main_eval_dirs = [d for d in dirs if d.parent.resolve() == main_eval_root.resolve()]
        main_eval_invocations = count_invocations(main_eval_dirs)
        main_eval_category_scores = {category: 0 for category in CRITERION_CATEGORIES}
        for scenario in main_eval_dirs:
            data, _ = load_criteria(scenario / "criteria.json")
            if data and isinstance(data.get("checklist"), list):
                for item in data["checklist"]:
                    if not isinstance(item, dict):
                        continue
                    category = item.get("category")
                    max_score = item.get("max_score")
                    if category in main_eval_category_scores and type(max_score) is int:
                        main_eval_category_scores[category] += max_score
        if main_eval_dirs and not main_eval_invocations["natural"]:
            failures.append("evals: main eval set must include a natural invocation scenario")
        # The mix rule spans two suites, so it only applies when both were given.
        reference_root = Path("evals-reference")
        reference_given = reference_root.exists() and any(
            path.resolve() == reference_root.resolve() for path in paths if path.exists()
        )
        if reference_given:
            lift_dirs = [d for d in dirs if d.parent.name in {"evals", "evals-reference"}]
            if lift_dirs and not all(count_invocations(lift_dirs).values()):
                failures.append(
                    "evals and evals-reference together must include both natural and explicit invocation scenarios"
                )
        main_eval_total = sum(main_eval_category_scores.values())
        if main_eval_total:
            optional_quality = main_eval_category_scores["optional_quality"]
            safety = main_eval_category_scores["safety"]
            maintainability = main_eval_category_scores["maintainability"]
            if optional_quality < main_eval_total * 0.8:
                failures.append(
                    "evals: main eval set should be primarily Optional-quality scoring "
                    f"({optional_quality}/{main_eval_total})"
                )
            if safety < main_eval_total * 0.05:
                failures.append(
                    "evals: main eval set needs enough safety-check scoring for compile/behavior "
                    f"({safety}/{main_eval_total})"
                )
            if maintainability < main_eval_total * 0.05:
                failures.append(
                    "evals: main eval set needs enough maintainability scoring "
                    f"({maintainability}/{main_eval_total})"
                )
            if maintainability > main_eval_total * 0.15:
                failures.append(
                    "evals: main eval maintainability scoring should not obscure skill behavior "
                    f"({maintainability}/{main_eval_total})"
                )

    for path in paths:
        if path.is_dir():
            failures.extend(validate_numbering(path))
    failures.extend(validate_cross_suite_duplicates(dirs))
    overlaps = runtime_reference_overlaps(dirs)
    failures.extend(validate_runtime_reference_overlap(overlaps))
    warnings = runtime_reference_overlap_warnings(overlaps)
    failures.extend(validate_scenario_path_references())
    failures.extend(validate_runtime_references())
    failures.extend(validate_agent_docs_self_contained())

    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)

    if failures:
        for failure in failures:
            print(f"error: {failure}", file=sys.stderr)
        return 1

    print(
        f"Validated {len(dirs)} scenario(s): "
        f"{invocations['natural']} natural, {invocations['explicit']} explicit."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
