# Read by test-all.sh and test-changed.sh. With FUNNY_TEST_EVENTS set they also print what runs and how it ends, one JSON object in a line after `##funny-test`, for the live view of
# funny_run_checks. Without it they print nothing of this. Lines are short, so those of parts that run at once do not mix.
# FUNNY_TEST_EVENTS=joined is for a script that another one calls: that one has told how many parts there are.

event() { [ -z "$FUNNY_TEST_EVENTS" ] || printf '##funny-test %s\n' "$1"; }

# A text inside a JSON string: what is not ASCII or is a control character becomes `?`.
quoted() { printf %s "$1" | LC_ALL=C tr -c '\040-\176' '?' | cut -c1-300 | sed 's/\\/\\\\/g; s/"/\\"/g'; }

# started COUNT: how many parts will run.
started() { [ "$FUNNY_TEST_EVENTS" = joined ] || { event '{"e":"events-only"}'; event "{\"e\":\"run\",\"files\":$1}"; }; }

# began PART
began() { event "{\"e\":\"file\",\"file\":\"$1\"}"; }

# passed PART WHAT SECONDS, failed PART WHAT SECONDS WHY. A part may have several of these.
passed() { [ -z "$FUNNY_TEST_EVENTS" ] || event "{\"e\":\"test\",\"file\":\"$1\",\"name\":\"$(quoted "$2")\",\"state\":\"passed\",\"ms\":$(($3 * 1000))}"; }
failed() { [ -z "$FUNNY_TEST_EVENTS" ] || event "{\"e\":\"test\",\"file\":\"$1\",\"name\":\"$(quoted "$2")\",\"state\":\"failed\",\"ms\":$(($3 * 1000)),\"error\":{\"message\":\"$(quoted "$4")\"}}"; }

# ended PART SECONDS
ended() { event "{\"e\":\"file-end\",\"file\":\"$1\",\"ms\":$(($2 * 1000))}"; }

# watched PART LOG COMMAND...: runs a command that is one part, with its output in LOG, and gives its exit code.
watched() {
  part=$1 log=$2; shift 2; since=$(date +%s); began "$part"
  "$@" >"$log" 2>&1; code=$?
  took=$(($(date +%s) - since))
  if [ $code = 0 ]; then passed "$part" "$part" $took; else failed "$part" "$part" $took "exit $code, see $log"; fi
  ended "$part" $took
  return $code
}
