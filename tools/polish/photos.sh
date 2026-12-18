#!/bin/bash
# Has GitHub photograph routes and brings the photos here. [route polish, 18 Dec 2026]
#   bash tools/polish/photos.sh <folder> fuji shimanami          nine spots each, with the look checks
#   bash tools/polish/photos.sh <folder> fuji:4700,9000,12250    these places (metres)
#   bash tools/polish/photos.sh <folder> fuji quality=low        the Light setting
#   bash tools/polish/photos.sh <folder> fuji fuji:4700 both     Balanced and Light at once (Light into <folder>/low)
#   … fuji:9000@60,9000@-45                                     looking 60° left, 45° right
# A new request stops the one still running on the same branch. Commit your work first: it photographs the branch as pushed (it adds the request to photo-request.txt, commits and pushes that).
# Waits for the photos, 6–15 minutes. Cut off by a time limit? Run it again as:  bash tools/polish/photos.sh --get <folder>
set -e
cd "$(dirname "$0")/../.."
REPO=$(git remote get-url origin | sed -E 's#^.*github.com[:/]##; s#\.git$##; s#^.*/git/##')
B=$(git branch --show-current); [ "$B" = main ] && { echo "not on main"; exit 1; }
if [ "$1" = --get ]; then OUT=$2; else
  OUT=$1; shift; [ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "commit first"; exit 1; }
  echo "routes: $*" >> tools/polish/photo-request.txt; node tools/polish/photo-plan.mjs > /dev/null || { git checkout -q tools/polish/photo-request.txt; exit 1; }
  git commit -qm "Photos: $*" tools/polish/photo-request.txt; git push -q -u origin "$B"
fi
SHA=${PHOTO_SHA:-$(git log -1 --format=%H -- tools/polish/photo-request.txt)}; ID=
for i in $(seq 1 30); do ID=$(gh api "repos/$REPO/actions/runs?head_sha=$SHA" -q '[.workflow_runs[]|select(.name=="route photos")][0].id // empty'); [ -n "$ID" ] && break; sleep 4; done
[ -n "$ID" ] || { echo "no photo run for $SHA"; exit 1; }
echo "run $ID"
while S=$(gh api "repos/$REPO/actions/runs/$ID" -q '.status+" "+(.conclusion//"")'); [ "${S%% *}" != completed ]; do sleep 15; done
echo "$S"; mkdir -p "$OUT"; T=$(mktemp -d)
gh api "repos/$REPO/actions/runs/$ID/artifacts?per_page=100" -q '.artifacts[]|[.id,.name]|@tsv' | while read -r a n; do for t in 1 2 3 4; do gh api "repos/$REPO/actions/artifacts/$a/zip" > "$T/$n.zip" 2>/dev/null </dev/null && unzip -qo "$T/$n.zip" -d "$OUT" && break; [ $t = 4 ] && echo "MISSING: $n (run --get again)"; sleep 3; done; done
rm -rf "$T"; find "$OUT" -name '*.jpg' | wc -l
