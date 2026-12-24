#!/usr/bin/env bash
# The signed-in person's own GitHub year, as totals. A few small read-only calls, nothing is written.
#   bash github.sh <organisation> <year>
org=$1; y=$2
[ -n "$org" ] && [ -n "$y" ] || { echo "usage: github.sh <organisation> <year>" >&2; exit 2; }
feb=02-28; [ $((y % 4)) -eq 0 ] && feb=02-29

# One search for each month. GitHub stops a call after about ten seconds, so ask for few fields at a time.
months() { # <fields> <last day of each month>...
  local fields=$1 q="" d m; shift
  for d in "$@"; do m=${d%-*}
    q="$q m$m:search(type:ISSUE,first:100,query:\"org:$org author:@me is:pr is:merged merged:$y-$m-01..$y-$d\"){issueCount nodes{... on PullRequest{$fields}}}"; done
  echo "{$q}"
}

main() {
  gh api graphql -f query="$(months 'title createdAt mergedAt repository{name primaryLanguage{name}}' \
    01-31 $feb 03-31 04-30 05-31 06-30 07-31 08-31 09-30 10-31 11-30 12-31)" --jq '
  def rank: group_by(.) | map({name: .[0], value: length}) | sort_by(-.value);
  .data | to_entries | sort_by(.key) | map(.value) as $m | [$m[].nodes[]] as $p
  | if ($p | length) == 0 then {merged: 0} else {
    merged: ($m | map(.issueCount) | add), read: ($p | length), by_month: ($m | map(.issueCount)),
    repos: ($p | map(.repository.name) | unique | length),
    top: ($p | map(.repository.name) | rank[:5]),
    languages: ($p | map(.repository.primaryLanguage.name // empty) | rank[:10]),
    fixes: ($p | map(select(.title | test("\\bfix"; "i"))) | length),
    fastest_minutes: ($p | map(((.mergedAt | fromdate) - (.createdAt | fromdate)) / 60) | min | ceil),
    longest_title: ($p | map(.title | length) | max),
    friday_afternoon: ($p | map(.mergedAt | fromdate | strflocaltime("%u %H") | select(. >= "5 15" and . < "5 20")) | length),
    weekday: ($p | map(.createdAt | fromdate | strflocaltime("%A")) | rank[0])} end' 2>/dev/null
}

quarter() {
  gh api graphql -f query="$(months 'additions deletions' "$@")" --jq '[.data[].nodes[]]
  | "\(map(.additions) | add // 0) \(map(.deletions) | add // 0) \(map(select(.additions <= 1 and .deletions <= 1 and .additions + .deletions > 0)) | length)"' 2>/dev/null
}

# Lines are only printed if all four quarters answered.
{ quarter 01-31 $feb 03-31 & quarter 04-30 05-31 06-30 & quarter 07-31 08-31 09-30 & quarter 10-31 11-30 12-31 & wait; } |
  awk '/^[0-9]+ [0-9]+ [0-9]+$/ {n++; a+=$1; d+=$2; o+=$3} END {if (n == 4 && a + d > 0) printf "{\"added\":%d,\"deleted\":%d,\"one_line\":%d}\n", a, d, o}' &

# People whose pull requests they reviewed, without bots.
gh search prs --reviewed-by=@me --created="$y-01-01..$y-12-31" --owner="$org" --limit 1000 --json author --jq \
  '[.[] | select(.author.type == "User")] | {reviewed: length, people_helped: ([.[].author.login] | unique | length)}' -- -author:@me 2>/dev/null | grep '^{"' &
gh api -X GET search/commits -f q="author:@me org:$org author-date:$y-01-01..$y-12-31" -F per_page=1 --jq '{commits: .total_count}' 2>/dev/null | grep '^{"commits"' &

out=$(main) || out=$(main) || out=""
wait
case $out in '{"'*) echo "$out" ;; *) echo "GitHub did not answer the main call. Run this again, or leave GitHub out." >&2; exit 1 ;; esac
