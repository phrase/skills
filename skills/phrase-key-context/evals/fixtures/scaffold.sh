#!/usr/bin/env bash
# Builds a fixture repo in the current directory (the eval workspace).
#
#   scaffold.sh <fixture> [--no-token]
#
# Copies fixtures/<fixture>/repo, installs the fake Phrase CLI as ./bin/phrase with
# that fixture's canned Phrase data, writes a git-ignored .env with a fake token
# (unless --no-token), and commits everything so the agent starts from a clean tree.
set -euo pipefail

fixtures="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
name="${1:?usage: scaffold.sh <fixture> [--no-token]}"
token=yes
[[ "${2:-}" == "--no-token" ]] && token=no

src="$fixtures/$name"
[[ -d "$src/repo" ]] || { echo "unknown fixture: $name" >&2; exit 2; }

cp -R "$src/repo/." .
# Fixture files are stored under inert names so that nothing scanning the skills
# repo (or a project the skill is installed into) mistakes them for real config:
# a leading "dot-" becomes ".", and a ".fixture" suffix is dropped.
find . -depth -name 'dot-*' -not -path './.git/*' | while read -r p; do
  mv "$p" "$(dirname "$p")/.${p##*/dot-}"
done
find . -name '*.fixture' -not -path './.git/*' | while read -r p; do
  mv "$p" "${p%.fixture}"
done

mkdir -p bin/phrase-data
cp "$fixtures/fake-phrase/phrase" bin/phrase
chmod +x bin/phrase
cp -R "$src/phrase-data/." bin/phrase-data/
echo "fake-eval-token-5f2c9a" > bin/phrase-data/token
: > bin/phrase-data/calls.log

if [[ "$token" == yes ]]; then
  echo "PHRASE_ACCESS_TOKEN=fake-eval-token-5f2c9a" > .env
fi

git init -q -b main
git add -A
git -c user.name=eval -c user.email=eval@example.com commit -q -m "Initial commit"
echo "scaffolded $name in $PWD" >&2
