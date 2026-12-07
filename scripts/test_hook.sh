#!/usr/bin/env bash
# Run-evidence script for CA1 automation #1: sends good and bad requests to
# POST /hooks/homework and prints the status code and response for each.
# Usage: start the app with HOOK_TOKEN set, then:  bash scripts/test_hook.sh
URL="${HOOK_URL:-http://127.0.0.1:5000/hooks/homework}"
TOKEN="${HOOK_TOKEN:?Set HOOK_TOKEN first, e.g. export HOOK_TOKEN=your-secret}"
TODAY=$(date +%F)

send () {  # $1 = label, $2 = token, $3 = body
  echo "=== $1"
  curl -s -w "\n--> HTTP %{http_code}\n\n" -X POST "$URL" \
       -H "Content-Type: application/json" -H "X-Hook-Token: $2" -d "$3"
}

send "1. Good request"        "$TOKEN" "{\"class_name\":\"3rd Class B\",\"subject\":\"Maths\",\"title\":\"Page 42 sums\",\"date_set\":\"$TODAY\",\"publish\":true}"
send "2. Wrong token"         "wrong"  "{\"class_name\":\"3rd Class B\",\"subject\":\"Maths\",\"title\":\"x\"}"
send "3. Empty body"          "$TOKEN" ""
send "4. Missing fields"      "$TOKEN" "{\"title\":\"Only a title\"}"
send "5. Malformed date"      "$TOKEN" "{\"class_name\":\"3rd Class B\",\"subject\":\"Maths\",\"title\":\"x\",\"date_set\":\"not-a-date\"}"
send "6. Due before date set" "$TOKEN" "{\"class_name\":\"3rd Class B\",\"subject\":\"Maths\",\"title\":\"x\",\"date_set\":\"$TODAY\",\"due_date\":\"2020-01-01\"}"
send "7. Very long title"     "$TOKEN" "{\"class_name\":\"3rd Class B\",\"subject\":\"Maths\",\"title\":\"$(printf 'x%.0s' {1..250})\"}"
