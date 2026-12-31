#!/usr/bin/env bash
# Builds the site into _site/.
#   tools/build-site.sh                      clone each source in sources.json from GitHub (CI)
#   tools/build-site.sh --local <workspace>  export each source from a checkout under <workspace>, no network lookups
#   tools/build-site.sh --pins <file>        each source at the commit a site's versions.json names (publish.py)
# An older line of the reference that can't be built is left out and named in _src/lines-failed.
# Older lines of the reference are built once and kept in _cache/.
# Set DOCFX to run a docfx other than the one in .config/dotnet-tools.json.
set -euo pipefail

workspace=
pins=
while [ $# -gt 0 ]; do
  case $1 in
    --local) workspace=$(cd "${2:?--local needs the workspace folder}" && pwd); shift 2 ;;
    --pins) pins=$(realpath -e "${2:?--pins needs a versions.json}"); shift 2 ;;
    *) echo "usage: $0 [--local <workspace> | --pins <versions.json>]" >&2; exit 2 ;;
  esac
done
if [ -n "$workspace" ] && [ -n "$pins" ]; then
  echo "$0: --pins and --local can't be used together" >&2
  exit 2
fi

cd "$(dirname "$0")/.."
read -r -a docfx <<< "${DOCFX:-dotnet tool run docfx}"

# All generated and ignored by git.
rm -rf _src _site mod-development/reference/*/
mkdir -p _src
tools=$PWD/tools/site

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
  elif [ -n "$pins" ]; then
    # The commit, not the tag: a tag can be moved.
    pinned=$(python3 -I -c '
import json, re, sys
path, ident, repo = sys.argv[1:]
for s in json.load(open(path)):
    if s.get("id") == ident and s.get("repo") == repo:
        ref, commit = str(s.get("ref")), str(s.get("commit"))
        if re.fullmatch(r"v?[0-9]+(\.[0-9]+)*", ref) and re.fullmatch(r"[0-9a-f]{40}", commit):
            print(ref, commit)
            sys.exit()
sys.exit(f"pins: nothing for {ident}")
' "$pins" "$id" "$repo")
    read -r ref commit <<< "$pinned"
    git init -q "_src/$repo"
    git -C "_src/$repo" fetch -q --depth 1 "https://github.com/Wobbly-CWAN/$repo.git" "$commit"
    git -C "_src/$repo" checkout -q FETCH_HEAD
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
python3 -I -c '
import json, sys
a = sys.argv[1:]
out = [dict(zip(("id", "repo", "ref", "commit"), a[i:i+4])) for i in range(0, len(a), 4)]
json.dump(out, open("_src/versions.json", "w"), indent=2)
' "${versions[@]}"

"${docfx[@]}" metadata docfx.json

# set_pages <id> <repo> <version> <title> <notice> <editions> <folder of the C# set> [<why there are no marks>]
# The Game Pass marks, then the start page of a set, plus the snippets mod-development/reference/index.md and
# overwrite/ include. Run from the folder that holds _src/ and the set.
set_pages() {
  local id=$1 repo=$2 version=$3 title=$4 notice=$5 editions=$6 dir=$7 unmarked=${8:-Built from the Steam build.}
  local marked= both text
  if [ "$editions" = yes ]; then
    python3 -I -B "$tools/editions.py" --steam "$dir" --gamepass "_src/meta/$id-gamepass" \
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
    both=$unmarked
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
}

# set_folder <id>: sets $base to the set's folder.
set_folder() {
  base=mod-development/reference/$1
  [ "$1" = toolkit ] || [ "$1" = wobblyscript ] || base=mod-development/reference/mods/$1
}

while IFS=$'\t' read -r id repo ref title notice editions; do
  for ((i = 0; i < ${#versions[@]}; i += 4)); do
    [ "${versions[i]}" = "$id" ] && version=${versions[i + 2]#v}
  done
  set_folder "$id"
  [ "$id" != wobblyscript ] || base=$base/csharp
  set_pages "$id" "$repo" "$version" "$title" "$notice" "$editions" "$base"
done <<< "$sources"

# The Lua calls pages (lua.md and lua/), from docs/script-calls.md and docs/lua-builtins.md at the same tag as the C# set.
for ((i = 0; i < ${#versions[@]}; i += 4)); do
  [ "${versions[i]}" != wobblyscript ] || python3 -I -B "$tools/lua_calls.py" --source "_src/${versions[i + 1]}" \
    --tag "${versions[i + 2]}" --out mod-development/reference/wobblyscript --manuals _manuals --previews \
    --article data/lua/from-1.1.md
done

# The pictures and clips taken in the game (data/previews.json): checks them and puts the C# ones on their members.
python3 -I -B "$tools/previews.py"

# Older lines: the latest patch of each major.minor below the one above, from release tags. Each is a DocFX run
# of its own, so its names can't clash with another line's and its pages stay out of the search. A tag never
# changes, so the output is kept in _cache/ and reused.
# build_line <id> <repo> <title> <notice> <editions> <line> <tag> <folder for the output>
build_line() {
  local id=$1 repo=$2 title=$3 notice=$4 editions=$5 line=$6 tag=$7 out=$8
  local project=_src/lines/$1-$6 steam= unmarked=
  set_folder "$id"
  local mine=$base/$line
  rm -rf "$project"
  mkdir -p "$project/_src/$repo"
  if [ -n "$workspace" ]; then
    git -C "$workspace/$repo" archive "$tag" | tar -x -C "$project/_src/$repo"
  else
    git clone --quiet --depth 1 --branch "$tag" "https://github.com/Wobbly-CWAN/$repo.git" "$project/_src/$repo"
  fi
  # A tag from before the Game Pass build.
  if [ "$editions" = yes ] && ! grep -rqs --include='*.csproj' --include='*.props' 'net6\.0' "$project/_src/$repo"; then
    editions=no steam=--steam-only unmarked='This version was Steam only.'
  fi
  python3 -I -B "$tools/versions.py" project "$project" "$id" "$repo" "$line" $steam
  (
    cd "$project"
    "${docfx[@]}" metadata docfx.json
    csharp=$mine
    [ "$id" != wobblyscript ] || csharp=$mine/csharp
    set_pages "$id" "$repo" "${tag#v}" "$title" "$notice" "$editions" "$csharp" "$unmarked"
    if [ "$id" = wobblyscript ]; then
      python3 -I -B "$tools/lua_calls.py" --source "_src/$repo" --tag "$tag" --out "$mine" > lua.log
      # A page made from the kept copy would show another version's calls.
      ! grep -q 'script calls left out' lua.log || { sed 's/^warning: /old line: /' lua.log >&2; exit 1; }
    fi
  )
  python3 -I -B "$tools/versions.py" line-toc "$project" "$id" "$line" "$title"
  (cd "$project" && "${docfx[@]}" build docfx.json)
  rm -rf "$out.part"
  cp -r "$project/_site/$mine" "$out.part"
  mv "$out.part" "$out"
  rm -rf "$project"
}

# The tags of a repo, asked for up to three times: a short outage must not cost the site its older versions.
list_tags() {
  local try
  for try in 1 2 3; do
    git ls-remote --tags "https://github.com/Wobbly-CWAN/$1.git" | sed 's|.*refs/tags/||' && return
    [ "$try" = 3 ] || sleep $((try * 10))
  done
  return 1
}

mkdir -p _cache
cache_key=$(python3 -I -B "$tools/versions.py" key)
kept=()
built=()
: > _src/lines.tsv
: > _src/lines-failed
while IFS=$'\t' read -r id repo ref title notice editions min; do
  for ((i = 0; i < ${#versions[@]}; i += 4)); do
    [ "${versions[i]}" = "$id" ] && latest=${versions[i + 2]}
  done
  if [ -n "$workspace" ]; then
    tags=$(git -C "$workspace/$repo" tag -l) || tags=unknown
  else
    tags=$(list_tags "$repo") || tags=unknown
  fi
  if [ "$tags" = unknown ]; then
    # The older versions kept from the last build stand in for the list.
    tags=
    for entry in "_cache/$id-$repo"-v*-"$cache_key"/; do
      [ -d "$entry" ] || continue
      entry=${entry%-"$cache_key"/}
      tags+=${entry##*-}$'\n'
    done
    [ -z "$tags" ] || echo "warning: $id: the release tags can't be listed: the older versions kept from the last build are used" >&2
  fi
  if [ -z "$tags" ]; then
    echo "$id: ERROR: the release tags can't be listed: no older versions" >&2
    echo "$id (no tag list)" >> _src/lines-failed
    continue
  fi
  old=$(python3 -I -B "$tools/versions.py" lines --latest "$latest" ${min:+--min "$min"} <<< "$tags")
  while IFS=$'\t' read -r line tag; do
    [ -n "$line" ] || continue
    entry=_cache/$id-$repo-$tag-$cache_key
    if [ -d "$entry" ]; then
      echo "$id $line: $tag (kept)"
    else
      echo "$id $line: $tag"
      # One old line must not stop the site. Not inside "if" or "||": bash would ignore errexit in there.
      set +e
      (set -e; build_line "$id" "$repo" "$title" "$notice" "$editions" "$line" "$tag" "$entry")
      status=$?
      set -e
      if [ "$status" != 0 ]; then
        echo "$id $line: ERROR: $tag can't be built: left out" >&2
        echo "$id $line ($tag)" >> _src/lines-failed
        continue
      fi
    fi
    kept+=("${entry#_cache/}")
    built+=("$id"$'\t'"$line"$'\t'"$tag")
    printf '%s\t%s\t%s\n' "$id" "$line" "$tag" >> _src/lines.tsv
  done <<< "$old"
done <<< "$(python3 -I -c '
import json
for s in json.load(open("sources.json")):
    print("\t".join([s["id"], s["repo"], s["ref"], s["title"], s["notice"], "yes" if s.get("editions") else "no",
                     s.get("min_version", "")]))
')"
# Only what this site uses is kept; "keys" names it for the workflow's cache.
for entry in _cache/*/; do
  [ -d "$entry" ] || continue
  name=$(basename "$entry")
  [[ " ${kept[*]} " == *" $name "* ]] || rm -rf "$entry"
done
printf '%s\n' "${kept[@]}" > _cache/keys

python3 -I -B "$tools/versions.py" record _src/versions.json _src/lines.tsv

"${docfx[@]}" build docfx.json --warningsAsErrors
# The older lines, each at <set>/<line>/; their pages use the main build's scripts and styles.
while IFS=$'\t' read -r id line tag; do
  [ -n "$id" ] || continue
  set_folder "$id"
  repo=$(python3 -I -c 'import json, sys; print(next(s["repo"] for s in json.load(open("sources.json")) if s["id"] == sys.argv[1]))' "$id")
  cp -r "_cache/$id-$repo-$tag-$cache_key" "_site/$base/$line"
done < _src/lines.tsv
# The section list and the trail, written into each page so they are there on the first frame.
python3 -I -B tools/site/static_nav.py _site/mod-development
cp _src/versions.json _site/versions.json
# The addresses of Lua pages that only older versions have. After the older versions are in place.
python3 -I -B tools/site/moved.py _site
# The version control on every reference page, and the notice on the older ones.
python3 -I -B tools/site/versions.py stamp _site
# Source maps nobody needs, and a file list that records the build machine's folder.
rm -f _site/public/*.map _site/manifest.json
