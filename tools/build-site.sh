#!/usr/bin/env bash
# Builds the site into _site/.
#   tools/build-site.sh                      clone each source in sources.json from GitHub (CI)
#   tools/build-site.sh --local <workspace>  export each source from a checkout under <workspace>, no network lookups
# Set DOCFX to run a docfx other than the one in .config/dotnet-tools.json.
set -euo pipefail

workspace=
if [ "${1:-}" = --local ]; then
  workspace=$(cd "${2:?--local needs the workspace folder}" && pwd)
elif [ $# -gt 0 ]; then
  echo "usage: $0 [--local <workspace>]" >&2
  exit 2
fi

cd "$(dirname "$0")/.."
read -r -a docfx <<< "${DOCFX:-dotnet tool run docfx}"

# All generated and ignored by git.
rm -rf _src _site mod-development/reference/*/
mkdir -p _src

# id, repo, ref, title, notice, editions
sources=$(python3 -I -c '
import json
for s in json.load(open("sources.json")):
    print("\t".join([s["id"], s["repo"], s["ref"], s["title"], s["notice"], "yes" if s.get("editions") else "no"]))
')

versions=()
while IFS=$'\t' read -r id repo ref title notice editions; do
  if [ -n "$workspace" ]; then
    if [ "$ref" = latest-release ]; then
      ref=$(git -C "$workspace/$repo" describe --tags --abbrev=0 --match 'v*')
    fi
    commit=$(git -C "$workspace/$repo" rev-parse "$ref^{commit}")
    mkdir -p "_src/$repo"
    git -C "$workspace/$repo" archive "$ref" | tar -x -C "_src/$repo"
  else
    if [ "$ref" = latest-release ]; then
      ref=$(gh api "repos/Wobbly-CWAN/$repo/releases/latest" -q .tag_name)
    fi
    git clone --quiet --depth 1 --branch "$ref" "https://github.com/Wobbly-CWAN/$repo.git" "_src/$repo"
    commit=$(git -C "_src/$repo" rev-parse HEAD)
  fi
  echo "$id: $repo $ref ($commit)"
  versions+=("$id" "$repo" "$ref" "$commit")
done <<< "$sources"

"${docfx[@]}" metadata docfx.json

# The Game Pass marks, then the start page of each set, plus the snippets mod-development/reference/index.md and
# overwrite/ include.
while IFS=$'\t' read -r id repo ref title notice editions; do
  for ((i = 0; i < ${#versions[@]}; i += 4)); do
    [ "${versions[i]}" = "$id" ] && version=${versions[i + 2]#v}
  done
  dir=mod-development/reference/$id
  [ "$id" = toolkit ] || dir=mod-development/reference/mods/$id
  [ "$id" != wobblyscript ] || dir=mod-development/reference/wobblyscript/csharp
  marked=
  if [ "$editions" = yes ]; then
    python3 -I -B tools/site/editions.py --steam "$dir" --gamepass "_src/meta/$id-gamepass" \
      --diff-page "$dir/editions.md" --title "$title" --version "$version" --uid "$id-editions"
    [ ! -f "$dir/editions.md" ] || marked=1
    # The differences page is the first entry of the set in the section's navigation
    # (mod-development/toc.yml pulls this toc.yml in).
    if [ -n "$marked" ]; then
      sed -i '0,/^items:$/s//items:\n- name: Steam and Game Pass differences\n  href: editions.md/' "$dir/toc.yml"
      grep -qx -- '- name: Steam and Game Pass differences' "$dir/toc.yml" || { echo "$dir/toc.yml: no place for the differences page" >&2; exit 1; }
    fi
  fi
  if [ -n "$marked" ]; then
    both="One reference covers both editions of the game. A member with no mark is the same on Steam and Game Pass; \"Steam only\", \"Game Pass only\" or \"Differs on Game Pass\" says otherwise, and [this page](xref:$id-editions) lists them all."
  elif [ "$editions" = yes ]; then
    both="The same on Steam and Game Pass."
  else
    both="Built from the Steam build."
  fi
  case $notice in
    unfrozen) text="> [!WARNING]
> This is $title $version. The API isn't frozen yet: until 1.0, names and signatures can still change between releases. The [changelog](https://github.com/Wobbly-CWAN/$repo/blob/main/CHANGELOG.md) says what changed.
>
> $both" ;;
    released) text="> [!NOTE]
> This is $title $version.
>
> $both" ;;
    *) echo "unknown notice kind: $notice" >&2; exit 1 ;;
  esac
  printf '%s' "$version" > "$dir/_version.md"
  printf '%s\n' "$text" > "$dir/_notice.md"
  {
    printf -- '---\ntitle: %s\n---\n\n# %s %s\n\n%s\n' "$title" "$title" "$version" "$text"
    [ -z "$marked" ] || printf '\n[What differs between Steam and Game Pass](editions.md)\n'
    if [ "$id" = toolkit ]; then
      printf '\n## ModdingToolkit\n\nThe library: [namespace ModdingToolkit](ModdingToolkit.yml).\n'
      printf "\n## ModdingToolkit.Testing\n\nThe test kit: [namespace ModdingToolkit.Testing](ModdingToolkit.Testing.yml). It isn't packed yet and isn't under the compatibility rule.\n"
    fi
    if [ "$id" = wobblyscript ]; then
      printf '\n## WobblyScript\n\nFor mods that add script functions: [namespace WobblyScript](WobblyScript.yml).\n'
    fi
  } > "$dir/index.md"
done <<< "$sources"

# The Lua calls pages (lua.md and lua/), from docs/script-calls.md and docs/lua-builtins.md at the same tag as the C# set.
for ((i = 0; i < ${#versions[@]}; i += 4)); do
  [ "${versions[i]}" != wobblyscript ] || python3 -I -B tools/site/lua_calls.py --source "_src/${versions[i + 1]}" \
    --tag "${versions[i + 2]}" --out mod-development/reference/wobblyscript --manuals _manuals
done

python3 -I -c '
import json, sys
a = sys.argv[1:]
out = [dict(zip(("id", "repo", "ref", "commit"), a[i:i+4])) for i in range(0, len(a), 4)]
json.dump(out, open("_src/versions.json", "w"), indent=2)
' "${versions[@]}"

"${docfx[@]}" build docfx.json --warningsAsErrors
# The section list and the trail, written into each page so they are there on the first frame.
python3 -I -B tools/site/static_nav.py _site/mod-development
cp _src/versions.json _site/versions.json
# Source maps nobody needs, and a file list that records the build machine's folder.
rm -f _site/public/*.map _site/manifest.json
