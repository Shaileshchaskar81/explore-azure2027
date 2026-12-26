#!/usr/bin/env bash
# Test for infra/redact.sh (story 13.1). Every value below is made up. Never paste a real ID here.
# Run: bash infra/tests/redact_test.sh
set -u
cd "$(dirname "$0")/.." || exit 2

fail=0
check() {
  local name="$1" input="$2" expected="$3" actual
  actual=$(printf '%s\n' "$input" | bash redact.sh)
  if [ "$actual" = "$expected" ]; then
    echo "ok:   $name"
  else
    echo "FAIL: $name"
    echo "  expected: $expected"
    echo "  actual:   $actual"
    fail=1
  fi
}

check "a UUID becomes <id>" \
  "subscription 11111111-2222-3333-4444-555555555555 found" \
  "subscription <id> found"

check "an upper-case UUID becomes <id>" \
  "tenant AAAAAAAA-BBBB-CCCC-DDDD-EEEEEEEEEEEE found" \
  "tenant <id> found"

check "an email becomes <email>" \
  "alert goes to someone.made-up@example.com today" \
  "alert goes to <email> today"

check "a noreply commit address becomes <email>" \
  "Co-Authored-By: Someone <noreply@example.com>" \
  "Co-Authored-By: Someone <<email>>"

check "an encoded ID becomes <encoded-ids>" \
  "id=Y2xpZW50Q29uZmlncy9MYWRlLWFLZmFrZUZha2VGYWtl== done" \
  "id=<encoded-ids> done"

check "several values on one line are all masked" \
  "11111111-2222-3333-4444-555555555555 and a.b@example.org and Y2xpZW50Q29uZmlncy9ZmFrZQ" \
  "<id> and <email> and <encoded-ids>"

check "a line with nothing to mask is unchanged" \
  "Apply complete! Resources: 0 added, 0 changed, 0 destroyed." \
  "Apply complete! Resources: 0 added, 0 changed, 0 destroyed."

check "a short hex string that is not a UUID is unchanged" \
  "commit abc1234 and version 1.17.3" \
  "commit abc1234 and version 1.17.3"

if [ "$fail" -eq 0 ]; then echo "all redaction checks passed"; fi
exit $fail
