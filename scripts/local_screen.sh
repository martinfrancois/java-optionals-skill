#!/usr/bin/env bash
# Screen eval scenarios locally before spending Tessl credits: run each scenario
# through Claude Code with DeepSeek V4.1 Flash as the solver and grade the result
# with a Claude judge. Baseline mode gives the solver no skill context and decides
# suite placement; skill mode copies skills/java-optionals and rules/ into the work
# directory.
# Run with -h for usage; docs/agents/local-screening.md has the full method.
#
# Needs: a DeepSeek API key file at $DEEPSEEK_API_KEY_FILE (default
# ~/deepseek-api-key), the tessl and claude CLIs, python3. Output goes to
# $LOCAL_SCREEN_OUT (default .local-screen/, gitignored). Use -s for new run numbers.
# The judge uses the regular Claude login. Set LOCAL_SCREEN_TESSL_RUN to a
# saved eval JSON or override the judge with LOCAL_SCREEN_JUDGE.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  scripts/local_screen.sh [-n runs] [-p parallel] [-m baseline|skill] [-s start] <scenario-dir>...
  scripts/local_screen.sh --summary [-m baseline|skill]

Runs each scenario's task.md through Claude Code with DeepSeek V4.1 Flash as the
solver and grades every run against criteria.json with a Claude judge. See
docs/agents/local-screening.md. Only set LOCAL_SCREEN_ALLOW_NEWER=1 with
approval for approximate screening on a newer DeepSeek Flash revision.
USAGE
}

repo="$(cd "$(dirname "$0")/.." && pwd -P)"
out_root="${LOCAL_SCREEN_OUT:-$repo/.local-screen}"
key_file="${DEEPSEEK_API_KEY_FILE:-$HOME/deepseek-api-key}"
# The solver changes directories before it writes its output and reads the key.
[[ "$out_root" = /* ]] || out_root="$PWD/$out_root"
[[ "$key_file" = /* ]] || key_file="$PWD/$key_file"
runs=2; par=3; mode=baseline; start=1; summary=0
while [ $# -gt 0 ]; do
  case "$1" in
    -n|-p|-m|-s)
      if [ $# -lt 2 ]; then
        echo "$1 requires a value" >&2
        exit 2
      fi
      if [[ "$1" != -m && ! "$2" =~ ^[1-9][0-9]*$ ]]; then
        echo "$1 requires a positive integer" >&2
        exit 2
      fi
      ;;
  esac
  case "$1" in
    -n) runs="$2"; shift 2 ;;
    -p) par="$2"; shift 2 ;;
    -m) mode="$2"; shift 2 ;;
    -s) start="$2"; shift 2 ;;
    --summary) summary=1; shift ;;
    -h|--help) usage; exit 0 ;;
    --) shift; break ;;
    -*) echo "unknown flag $1" >&2; exit 2 ;;
    *) break ;;
  esac
done
case "$mode" in baseline|skill) ;; *) echo "-m takes baseline or skill, not $mode" >&2; exit 2 ;; esac
out="$out_root/$mode"
mkdir -p "$out"

if [ "$summary" = 1 ]; then
  exec python3 "$repo/scripts/local_screen_judge.py" --summary "$out"
fi

[ $# -gt 0 ] || { echo "no scenario directories given" >&2; exit 2; }
[ -r "$key_file" ] || { echo "DeepSeek API key file not readable: $key_file" >&2; exit 2; }

judge_model="$(python3 "$repo/scripts/local_screen_judge.py" --judge-model)"
export judge_model
cfg="$out_root/claude-config"
mkdir -p "$cfg"
[ -f "$cfg/settings.json" ] || printf '{"hasCompletedOnboarding":true}\n' > "$cfg/settings.json"

solve_one() {
  local scenario_dir="$1" i="$2" name run_dir work prompt
  scenario_dir="$(cd "$scenario_dir" && pwd -P)"
  name="$(basename "$scenario_dir")"
  run_dir="$out/$name/run-$i"
  work="$run_dir/work"
  if [ -e "$run_dir" ]; then echo "[$name] run $i exists, skipping (use -s for new run numbers)"; return 0; fi
  local solver_model solver_exit=0
  solver_model="$(python3 "$repo/scripts/check_screen_model.py")" || return 1
  mkdir -p "$work"
  printf '%s\n' "$solver_model" > "$run_dir/solver-model.json"
  prompt="$(cat "$scenario_dir/task.md")"
  if [ "$mode" = skill ]; then
    mkdir -p "$work/.claude/skills"
    cp -a "$repo/skills/java-optionals" "$work/.claude/skills/"
    # Tessl installs rules/ into the agent's standing instructions, which Claude Code
    # reads from CLAUDE.md in the work directory. The judge skips that file.
    if compgen -G "$repo/rules/*.md" > /dev/null; then
      cat "$repo"/rules/*.md > "$work/CLAUDE.md" || return 1
    fi
    prompt="Use the java-optionals skill available in this project for this task.

$prompt"
  fi
  echo "[$name] run $i ($mode)"
  # An interrupted worker must not leave an apparently successful attempt.
  printf 'pending\n' > "$run_dir/solver.exit" || return 1
  # The solver's stderr can echo the DeepSeek key, so it never reaches a file.
  (
    cd "$work" || exit 1
    CLAUDE_CONFIG_DIR="$cfg" \
    ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic \
    ANTHROPIC_API_KEY="$(cat "$key_file")" \
    timeout 900 claude -p --model deepseek-flash --output-format json \
      --restricted --permission-mode acceptEdits --permission-prompts none --max-turns 40 \
      "$prompt" > "$run_dir/solver.json" 2>/dev/null
  ) || solver_exit=$?
  printf '%s\n' "$solver_exit" > "$run_dir/solver.exit" || return 1
  if [ "$solver_exit" -ne 0 ]; then
    echo "[$name] run $i: solver exited with status $solver_exit, skipping judge" >&2
    return 1
  fi
  DEEPSEEK_API_KEY_FILE="$key_file" python3 "$repo/scripts/local_screen_judge.py" \
    "$scenario_dir" "$run_dir" "$judge_model" "$mode"
}
export -f solve_one
export out mode cfg key_file repo

runs_to_do=()
for s in "$@"; do
  for i in $(seq "$start" $((start + runs - 1))); do runs_to_do+=("$s"$'\t'"$i"); done
done
printf '%s\n' "${runs_to_do[@]}" | xargs -P "$par" -L 1 bash -c 'solve_one "$0" "$1"'
