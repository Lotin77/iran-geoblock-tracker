#!/usr/bin/env bash
# probe.sh: one light GET per URL, read "id<TAB>url" lines from stdin.
# Prints one line per URL: R<TAB>id<TAB>curl-exit<TAB>write-out-json<TAB>base64(first 24 KB of body)
# Writes no files. Needs only bash, curl (>= 7.75), head and base64.
GAP="${GAP:-2}"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
probe() {
  local out w body rc
  out=$(curl -sS -k -L -b "" --max-redirs 6 --connect-timeout 10 -m 15 --compressed \
        -A "$UA" -H 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8' \
        -H 'Accept-Language: fa-IR,fa;q=0.9,en;q=0.8' \
        -w '\n@@W@@%{json}' "$1" 2>/dev/null)
  rc=$?
  w="${out##*@@W@@}"; body="${out%@@W@@*}"
  [ "$w" = "$out" ] && w='{}' && body=""
  printf 'R\t%s\t%s\t%s\t%s\n' "$2" "$rc" "$(printf %s "$w" | tr -d '\n\t')" "$(printf %s "$body" | head -c 24000 | base64 -w0)"
}
first=1
while IFS=$'\t' read -r id url; do
  [ -z "$url" ] && continue
  [ $first = 1 ] || sleep "$GAP"; first=0
  probe "$url" "$id" 2>/dev/null
done
