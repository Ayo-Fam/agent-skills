#!/usr/bin/env bash
# Survey every clone of one repository under a folder. Read-only unless --fetch is given.
# Usage: survey.sh [--fetch] [--depth N] [--host HOST] <owner>/<repo> [search-root]
#   --fetch   run `git fetch --prune origin` in each clone first. This updates and removes
#             remote-tracking refs and can add tags, so use it only when cleaning was
#             requested. It never removes a local tag.
#   --depth   how deep to look for clones below the search root (default 8)
#   --host    the remote host the repository must be on (default github.com)
set -u
# Reading status must not refresh and rewrite a clone's index.
export GIT_OPTIONAL_LOCKS=0
usage() { echo "usage: survey.sh [--fetch] [--depth N] [--host HOST] <owner>/<repo> [search-root]" >&2; exit 2; }
fetch=0; depth=8; host=github.com
while [ $# -gt 0 ]; do
  case "$1" in
    --fetch) fetch=1; shift ;;
    --depth) [ $# -ge 2 ] || usage; depth=$2; shift 2 ;;
    --host) [ $# -ge 2 ] || usage; host=$2; shift 2 ;;
    --) shift; break ;;
    -*) usage ;;
    *) break ;;
  esac
done
[ $# -ge 1 ] && [ $# -le 2 ] || usage
case "$depth" in ''|*[!0-9]*) usage ;; esac
slug=$(printf '%s' "$1" | tr 'A-Z' 'a-z')
case "$slug" in */*/*|/*|*/) usage ;; */*) ;; *) usage ;; esac
host=$(printf '%s' "$host" | tr 'A-Z' 'a-z')
root=${2:-$HOME}
[ -d "$root" ] || { echo "no such folder: $root" >&2; exit 2; }
pruned="Library node_modules .Trash .cache .npm"

# Prints "<host> <owner>/<repo>" for https, ssh and scp-style remote addresses.
remote_id() {
  printf '%s' "$1" | tr 'A-Z' 'a-z' | sed -E \
    -e 's#\.git/?$##' \
    -e 's#^[a-z+]+://([^@/]*@)?([^/:]+)(:[0-9]+)?/(.*)$#\2 \4#' \
    -e 's#^([^@/]*@)?([^/:]+):(.*)$#\2 \3#'
}

errors=$(mktemp "${TMPDIR:-/tmp}/survey-errors.XXXXXX") || exit 1
list=$(mktemp "${TMPDIR:-/tmp}/survey-list.XXXXXX") || exit 1
trap 'rm -f "$errors" "$list"' EXIT
# "$root/." keeps the search root itself from being skipped when it has one of the skipped names.
find "$root/." -maxdepth "$depth" \( -name Library -o -name node_modules -o -name .Trash -o -name .cache -o -name .npm \) -prune -o -name .git -print 2> "$errors" | sed 's#/\./#/#' > "$list"

echo "== $(hostname) $(date '+%Y-%m-%d %H:%M %Z')"
found=0
while IFS= read -r gitpath; do
  d=$(dirname "$gitpath")
  # The address Git really uses, after any url.<base>.insteadOf rewrite: that is what a fetch contacts.
  url=$(git -C "$d" remote get-url origin 2>/dev/null) || continue
  [ "$(remote_id "$url")" = "$host $slug" ] || continue
  found=$((found + 1))
  fetched=skipped
  if [ "$fetch" = 1 ]; then
    fetched=ok
    # Prune remote-tracking branches only: never local tags, whatever the clone's settings say.
    git -C "$d" -c fetch.pruneTags=false -c remote.origin.pruneTags=false fetch -q --prune origin 2>/dev/null || fetched=FAILED
  fi
  branch=$(git -C "$d" branch --show-current)
  head=$(git -C "$d" rev-parse --short HEAD 2>/dev/null)
  dirty=$(git -C "$d" status --porcelain 2>/dev/null | wc -l | tr -d ' ')
  ignored=$(git -C "$d" status --porcelain --ignored 2>/dev/null | grep -c '^!!')
  stash=$(git -C "$d" stash list 2>/dev/null | wc -l | tr -d ' ')
  behind=$(git -C "$d" rev-list --count HEAD..origin/main 2>/dev/null || echo '?')
  echo "$d"
  echo "   branch=${branch:-detached} head=$head fetch=$fetched uncommitted=$dirty ignored=$ignored stash=$stash behind_main=$behind"
  git -C "$d" status --porcelain 2>/dev/null | head -8 | sed 's/^/     /'
  # Branches and worktrees are shared by every worktree of one clone: list them once, from the main one.
  if [ -d "$gitpath" ]; then
    echo "   worktrees=$(git -C "$d" worktree list | wc -l | tr -d ' ')"
    git -C "$d" for-each-ref --format='%(refname:short)' refs/heads | while IFS= read -r b; do
      n=$(git -C "$d" rev-list --count "$b" --not --remotes=origin 2>/dev/null || echo '?')
      [ "$n" = 0 ] || echo "     local-only commits: $b ($n)"
    done
  fi
done < "$list"
unread=$(wc -l < "$errors" | tr -d ' ')
echo "clones found: $found"
echo "coverage: under $root to depth $depth, on $host; not searched: folders named $pruned; unreadable paths: $unread"
[ "$fetch" = 1 ] || echo "note: no fetch was run, so behind_main and local-only counts use the last fetched state"
if [ "$unread" != 0 ]; then
  echo "first unreadable paths:"
  head -5 "$errors" | sed 's/^/   /'
fi
