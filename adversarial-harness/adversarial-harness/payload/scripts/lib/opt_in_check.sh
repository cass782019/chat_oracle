#!/usr/bin/env bash
# Retorna 0 (true) se o projeto atual optou pelo adversarial review.

opt_in_check() {
  if [[ -n "${CLAUDE_ADVERSARIAL_REVIEW:-}" ]]; then
    return 0
  fi
  local root
  root=$(git rev-parse --show-toplevel 2>/dev/null) || return 1
  [[ -f "$root/.adversarial-review.yml" ]]
}
