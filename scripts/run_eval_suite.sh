#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  scripts/run_eval_suite.sh <main|reference|regression> [scenario ...] [-- tessl eval run args...]

Runs hosted Tessl evals with the repository's variant policy:
  main       -> baseline control and with-context
  reference  -> baseline control and with-context
  regression -> with-context only

Examples:
  scripts/run_eval_suite.sh main -- --label "main check"
  scripts/run_eval_suite.sh reference 01-display-name -- --label "targeted reference"
  scripts/run_eval_suite.sh regression -- --label "regression safety"
  scripts/run_eval_suite.sh main -- --agent claude:claude-sonnet-4-6 --label "representative model check"

Model-selection note:
  Do not pin Sonnet in default commands; the script runs with the current Tessl default solver.
  On accounts without model-selection entitlements (including many free plans), passing
  `--agent` for a specific model (for example, `claude:claude-sonnet-4-6`) can return
  a "Missing required entitlement" error. Prefer default commands for routine checks and
  save explicit model pins for accounts where modelSelection is enabled.
  If model-selection is available, Sonnet 4.6 or a better model is a good representative check.
  See Tessl model-selection and default-model discussions:
  - https://docs.tessl.io/changelog
  - https://tessl.io/blog/why-were-changing-our-default-eval-model/

Do not pass --variant, --variant-json, or --skip-baseline. This script chooses variants from the suite purpose.
The default Tessl solver is used unless an explicit --agent is passed after --.
The runner passes --skill java-optionals so with-context runs exercise this skill instead of relying on
solver auto-selection for final readiness evidence. It also passes --force so runs after a skill or
runner fix cannot reuse stale hosted solutions.
USAGE
}

print_suite_scenarios() {
  local dir="$1"
  local scenario

  for scenario in "$dir"/*; do
    if [[ -d "$scenario" ]]; then
      printf '  %s\n' "$(basename "$scenario")"
    fi
  done | sort
}

if [[ $# -lt 1 ]]; then
  usage >&2
  exit 2
fi

suite="$1"
shift

case "$suite" in
  main)
    source_dir="evals"
    variant_label="baseline control + with-context"
    ;;
  reference)
    source_dir="evals-reference"
    variant_label="baseline control + with-context"
    ;;
  regression)
    source_dir="evals-regression"
    variant_label="with-context only"
    ;;
  -h|--help|help)
    usage
    exit 0
    ;;
  *)
    echo "Unknown suite: $suite" >&2
    usage >&2
    exit 2
    ;;
esac

scenarios=()
extra_args=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --)
      shift
      extra_args=("$@")
      break
      ;;
    --variant|--variant=*|--variant-json|--variant-json=*|--skip-baseline|--skip-baseline=*)
      echo "Do not pass --variant, --variant-json, or --skip-baseline; scripts/run_eval_suite.sh chooses variants by suite." >&2
      exit 2
      ;;
    *)
      scenarios+=("$1")
      shift
      ;;
  esac
done

for arg in ${extra_args[@]+"${extra_args[@]}"}; do
  case "$arg" in
    --variant|--variant=*|--variant-json|--variant-json=*|--skip-baseline|--skip-baseline=*)
      echo "Do not pass --variant, --variant-json, or --skip-baseline; scripts/run_eval_suite.sh chooses variants by suite." >&2
      exit 2
      ;;
  esac
done

if ! command -v tessl >/dev/null 2>&1; then
  echo "tessl CLI is required to run hosted evals." >&2
  exit 127
fi

eval_run_help="$(tessl eval run --help 2>&1 || true)"
# Match the whole flag: newer CLIs list --variant-json but reject --variant.
if grep -qE -- '--variant([^-[:alnum:]]|$)' <<<"$eval_run_help"; then
  case "$suite" in
    main|reference)
      variant_args=(--variant without-context --variant with-context)
      ;;
    regression)
      variant_args=(--variant with-context)
      ;;
  esac
elif grep -q -- "--skip-baseline" <<<"$eval_run_help"; then
  case "$suite" in
    main|reference)
      variant_args=()
      ;;
    regression)
      variant_args=(--skip-baseline)
      ;;
  esac
else
  echo "Unsupported tessl eval run CLI: expected --variant or --skip-baseline support." >&2
  exit 2
fi

repo_root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
source_path="$repo_root/$source_dir"
staged_evals="$repo_root/evals"
skill_args=(--skill java-optionals)
freshness_args=(--force)

git_dir="$(git -C "$repo_root" rev-parse --absolute-git-dir 2>/dev/null || echo "$repo_root")"
lock_dir="$git_dir/run_eval_suite.lock"
lock_owned=false
restore_failed=false
tmp_dir=""
backup_evals=""

cleanup() {
  set +e
  if [[ -d "$backup_evals" ]]; then
    if ! rm -rf "${staged_evals:?}" || ! mv "$backup_evals" "$staged_evals"; then
      echo "Could not restore evals/. The original is still in $backup_evals" >&2
      restore_failed=true
    fi
  fi
  if [[ "$restore_failed" == false && -n "$tmp_dir" ]]; then
    rm -rf "${tmp_dir:?}"
  fi
  if [[ "$lock_owned" == true ]]; then
    rmdir "$lock_dir"
  fi
  if [[ "$restore_failed" == true ]]; then
    exit 1
  fi
}
trap cleanup EXIT

if ! mkdir "$lock_dir" 2>/dev/null; then
  echo "Cannot create $lock_dir. If no run is active, remove it and retry." >&2
  exit 1
fi
lock_owned=true

if [[ ! -d "$source_path" ]]; then
  echo "Missing suite directory: $source_path" >&2
  exit 1
fi

if [[ "$suite" == "main" && "${#scenarios[@]}" -eq 0 ]]; then
  echo "Running main eval suite from the linked plugin path."
  echo "Scenarios:"
  print_suite_scenarios "$source_path"
  echo "Eval mode: $variant_label"

  (
    cd "$repo_root"
    tessl eval run ${variant_args[@]+"${variant_args[@]}"} "${skill_args[@]}" "${freshness_args[@]}" ${extra_args[@]+"${extra_args[@]}"} .
  )
  # bash 3.2 doesn't stop at a failed subshell, so pass its status on.
  exit "$?"
fi

names=()
if [[ "${#scenarios[@]}" -gt 0 ]]; then
  suite_real="$(CDPATH='' cd -- "$source_path" && pwd -P)"
  for requested in ${scenarios[@]+"${scenarios[@]}"}; do
    if [[ -d "$source_path/$requested" ]]; then
      candidate="$source_path/$requested"
    elif [[ -d "$requested" ]]; then
      candidate="$requested"
    elif [[ -d "$repo_root/$requested" ]]; then
      candidate="$repo_root/$requested"
    else
      echo "Unknown $suite scenario: $requested" >&2
      exit 1
    fi
    candidate="$(CDPATH='' cd -P -- "$candidate" && pwd -P)"
    if [[ "${candidate%/*}" != "$suite_real" ]]; then
      echo "Scenario is not in $source_dir/: $requested" >&2
      exit 2
    fi
    names+=("${candidate##*/}")
  done
fi

tmp_dir="$(mktemp -d)"
backup_evals="$tmp_dir/evals-original"
if [[ "$suite" == "main" ]]; then
  source_path="$backup_evals"
fi

mv "$staged_evals" "$backup_evals"
mkdir -p "$staged_evals"

if [[ "${#scenarios[@]}" -eq 0 ]]; then
  found=false
  for scenario in "$source_path"/*; do
    if [[ -d "$scenario" ]]; then
      found=true
      cp -a "$scenario" "$staged_evals/"
    fi
  done
  if [[ "$found" == false ]]; then
    echo "No scenarios found in $source_path" >&2
    exit 1
  fi
else
  for name in ${names[@]+"${names[@]}"}; do
    cp -a "$source_path/$name" "$staged_evals/"
  done
fi

echo "Running $suite eval suite from the linked plugin path with a temporary evals/ staging area."
echo "Scenarios:"
print_suite_scenarios "$staged_evals"
echo "Eval mode: $variant_label"

(
  cd "$repo_root"
  tessl eval run ${variant_args[@]+"${variant_args[@]}"} "${skill_args[@]}" "${freshness_args[@]}" ${extra_args[@]+"${extra_args[@]}"} .
)
