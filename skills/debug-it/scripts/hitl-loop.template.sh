#!/usr/bin/env bash
# Human-in-the-loop (HITL) reproduction loop template for /debug-it.
# Copy this file, customize the steps below, and run it when automation
# cannot directly drive the failing interaction (e.g., manual SSO/hardware).
#
# Usage:
#   bash hitl-loop.template.sh
#
# Helpers:
#   step "<instruction>"     -> display instruction, wait for Enter
#   capture VAR "<question>" -> prompt user, store input in VAR
#
# Leave login/credentials to `step` (never echo secrets via `capture`).

set -euo pipefail

step() {
  printf '\n>>> %s\n' "$1"
  read -r -p "    [Enter when done] " _
}

capture() {
  local var="$1" question="$2" answer
  printf '\n>>> %s\n' "$question"
  read -r -p "    > " answer
  printf -v "$var" '%s' "$answer"
}

# --- customize below ----------------------------------------------------

step "Start the app locally and sign in with a test account."

capture REPRODUCED "Trigger the failing action. Did the symptom occur? (y/n)"
capture OBSERVED "Paste the exact redacted error message or observed behavior:"

# --- customize above ----------------------------------------------------

printf '\n--- Captured ---\n'
printf 'REPRODUCED=%s\n' "$REPRODUCED"
printf 'OBSERVED=%s\n' "$OBSERVED"
