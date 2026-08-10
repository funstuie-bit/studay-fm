#!/usr/bin/env bash
# Guard the public repo: fail if anything private or off-style sneaks in.
# Keep local terms in an external file.
set -uo pipefail

cd "$(dirname "$0")/.."

# Patterns that must never appear in the public tree.
#  - private LAN IPs, absolute home paths, obvious secrets
#  - em dashes and en dashes (house style: never)
PATTERNS='192\.168\.[0-9]|10\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]|/Users/[a-z]|/[U]sers/Shared/|/home/[a-z]+/|BEGIN (RSA|OPENSSH) PRIVATE KEY|sk-[a-zA-Z0-9]{20}|private [G]itea|'$'\342\200\224''|'$'\342\200\223'

# Do not scan the repo plumbing, binaries, or this script's own pattern list.
HITS=$(grep -rInE "$PATTERNS" . \
  --exclude-dir=.git \
  --exclude='.git' \
  --exclude='*.mp3' --exclude='*.wav' --exclude='*.png' --exclude='*.webp' \
  --exclude='scrub.sh' 2>/dev/null || true)

if [ -n "${STUDAYFM_SCRUB_FILE:-}" ]; then
  grep -rIlFi --exclude-dir=.git -f "$STUDAYFM_SCRUB_FILE" . >/dev/null
  case $? in
    1) ;;
    *) echo "External privacy check failed"; exit 1 ;;
  esac
fi

if [ -n "$HITS" ]; then
  echo "scrub FAILED: private markers or em dashes found:"
  echo "$HITS"
  exit 1
fi

echo "scrub OK: no private markers or em dashes."
