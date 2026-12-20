#!/usr/bin/env bash
# Harness checks (story 13.1): two rules from AGENTS.md, turned into checks that fail a pull request.
#   1. No Terraform state, plan or variable file may be tracked by git.
#   2. Every repo path that AGENTS.md names in backticks must exist, so the file does not go stale.
# Limits (on purpose, to keep the check simple): a path counts only if it is in backticks and starts with
# one of the top-level folders listed below, so add a new top-level folder to that list. A token that is only
# a folder name, such as `src/`, passes while the folder exists. A plan file is caught by its .tfplan ending,
# or by the plain name tfplan; a plan saved under any other name is not.
# Run it from anywhere inside the repo: bash .github/scripts/harness-check.sh
set -u
cd "$(git rev-parse --show-toplevel)" || exit 2

fail=0

# 1. Tracked state, plan and variable files (they can hold IDs and secrets).
bad=$(git ls-files | grep -E '(^|/)tfplan$|\.(tfstate|tfstate\.[A-Za-z0-9._-]+|tfplan|tfvars|tfvars\.json)$' || true)
if [ -n "$bad" ]; then
  echo "FAIL: these files must not be tracked (AGENTS.md hard rule 2):"
  echo "$bad" | sed 's/^/  /'
  fail=1
else
  echo "ok: no state, plan or tfvars file is tracked"
fi

# 2. Paths named in AGENTS.md. Only backticked tokens that start with a top-level folder of this repo and
#    hold no spaces count. A token with * is a pattern and must match at least one file.
if [ ! -f AGENTS.md ]; then
  echo "FAIL: AGENTS.md is missing"
  fail=1
else
  checked=0
  missing=""
  while IFS= read -r p; do
    [ -z "$p" ] && continue
    checked=$((checked + 1))
    case "$p" in
      *'*'*) compgen -G "$p" > /dev/null || missing="$missing$p"$'\n' ;;
      *) [ -e "$p" ] || missing="$missing$p"$'\n' ;;
    esac
  done < <(grep -o '`[^`]*`' AGENTS.md | tr -d '`' \
           | grep -E '^(docs|infra|src|evals|pilot|cost-governance|\.github|\.claude)/' \
           | grep -v -E '[[:space:]<>]|\.\.\.' | sort -u)
  if [ -n "$missing" ]; then
    echo "FAIL: AGENTS.md names paths that do not exist:"
    printf '%s' "$missing" | sed 's/^/  /'
    fail=1
  else
    echo "ok: all $checked paths named in AGENTS.md exist"
  fi
fi

exit $fail
