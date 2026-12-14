#!/usr/bin/env bash
# One-shot recheck runner, fired by dpd-openaeo-recheck.timer (2027-01-14).
# Runs an omp agent on the handoff brief and records its output in logs/.
# It never commits; the owner reviews and commits the plan.md edits.
set -u
repo=/home/bodhirasa/MyFiles/3_Active/dpd-db
cd "$repo" || exit 1
log="logs/openaeo_recheck_$(date +%Y%m%d).log"
{
  date -u +"%Y-%m-%dT%H:%M:%SZ recheck start"
  /home/bodhirasa/.local/bin/omp -p @"$(dirname "$0")/recheck_prompt.md" --cwd "$repo"
  code=$?
  date -u +"%Y-%m-%dT%H:%M:%SZ recheck done (exit $code)"
} >> "$log" 2>&1
notify-send -u critical "DPD openaeo recheck" "scheduled run finished — see logs/openaeo_recheck_$(date +%Y%m%d).log" 2>/dev/null || true
