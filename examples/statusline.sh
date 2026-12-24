#!/usr/bin/env bash
set -uo pipefail

input="$(cat)"

printf '%s' "$input" | jq -r '
  def pct(p): if p == null then "-" else (p | floor | tostring) + "%" end;
  [ "[" + (.model.display_name // "?") + "]",
    "ctx " + pct(.context_window.used_percentage),
    "5h "  + pct(.rate_limits.five_hour.used_percentage),
    "7d "  + pct(.rate_limits.seven_day.used_percentage),
    "$" + ((.cost.total_cost_usd // 0) * 100 | floor / 100 | tostring)
  ] | join("  ")'
