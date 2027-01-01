# The Wobbly-CWAN website

This repo builds [wobbly-cwan.github.io](https://wobbly-cwan.github.io/): the home of
[CWAN](https://github.com/Wobbly-CWAN/CWAN), the mod manager for
[Wobbly Life](https://store.steampowered.com/app/1211020/Wobbly_Life/), with the mod catalog, the install guide and
the pages for people who make mods.

The pages under Mod Development are written here, in `mod-development/`. The reference is generated from the
ModdingToolkit and WobblyScript releases, the mod pages from the catalog, and each mod's manual from its own repo.
The site is rebuilt on every push and once a day.

Something wrong or missing? [Open an issue](https://github.com/Wobbly-CWAN/wobbly-cwan.github.io/issues).

## Building the site

You need the .NET SDK and Python with `tools/site/requirements.txt`.

    dotnet tool restore
    tools/build-site.sh                                   # DocFX: the Mod Development pages
    python3 tools/site/fetch_manuals.py --meta <CWAN-meta> --out _manuals   # mods' manuals, from GitHub
    python3 tools/site/build.py --meta <CWAN-meta> --media <mod pictures> --manuals _manuals --out _site
    tools/check-site.sh

`<CWAN-meta>` is a checkout of the catalog, and `<mod pictures>` a folder with the published `index.json` and its files.
`_manuals/` is also the cache and the last good copy of each manual. `--local <folder of checkouts>` reads them from disk instead, and `--ref <Id>=<git ref>` previews one before its release.

A mod whose catalog entry points `resources.manual` at a folder of Markdown in its own GitHub repository gets those pages under `/mods/<id>/manual/`. `build.py --manuals <folder>` makes them from a fetched copy; without it the mod's Manual button goes to GitHub. `manuals_off` in `data/site.yml` turns one mod's pages off.

The player guides (`/install/`, `/friends/` and so on) are made by `tools/site/build.py`. Their list, their order and the Guides start page are in `tools/site/guides.py`; a new guide gets its entry there.

The top bar and footer are defined once, in `tools/site/chrome.py`. After changing them, run `python3 tools/site/build.py --sync-chrome`.

`templates/cwan/layout/_master.tmpl` is a copy of DocFX 2.82.0's `modern` master page with our bar and footer. When you upgrade DocFX, compare it with the new stock file again. Ours differs in four more places: the panel title, the `cwan:toc-top` marker, the `cwan-secnav` button and the `cwan-crumbs` wrapper. The section has one navigation list, `mod-development/toc.yml`.
