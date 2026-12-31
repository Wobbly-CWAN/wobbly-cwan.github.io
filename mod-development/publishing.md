---
title: Publish your mod
---

# Publish your mod

This page takes a mod from your PC to the CWAN catalog, where players can install it. It's written for a mod made from the template, as in [Make your first mod](getting-started.md), and uses that page's example name, `HelloWobbly`. For a mod made another way, read [Bring your mod to CWAN](bring-your-mod.md).

<figure class="dia" id="from-your-pc-to-a-player">
<svg viewBox="0 0 360 338" role="img" aria-label="Four steps: you build and try the mod on your PC, a tag makes a GitHub release, one file goes into the catalog by pull request, and players install it with CWAN.">
<rect class="b" x="10" y="10" width="340" height="60" rx="10"/>
<text x="24" y="35">Your PC</text><text class="s" x="24" y="56">Build it and try it in the modded instance</text>
<path class="l" d="M180 70V84"/><path class="a" d="M180 95l-7-11h14z"/>
<rect class="b" x="10" y="96" width="340" height="60" rx="10"/>
<text x="24" y="121">Your GitHub release</text><text class="s" x="24" y="142">Push a tag; GitHub makes the zips</text>
<path class="l" d="M180 156V170"/><path class="a" d="M180 181l-7-11h14z"/>
<rect class="b" x="10" y="182" width="340" height="60" rx="10"/>
<text x="24" y="207">The catalog</text><text class="s" x="24" y="228">One small file, by pull request</text>
<path class="l" d="M180 242V256"/><path class="a" d="M180 267l-7-11h14z"/>
<rect class="hi" x="10" y="268" width="340" height="60" rx="10"/>
<text x="24" y="293">CWAN</text><text class="s" x="24" y="314">Players find your mod and install it</text>
</svg>
</figure>

Before you publish, read [For mod authors](for-authors.md).

## Put your mod on GitHub

You need a public GitHub repo with your mod in it. If it isn't the one you named when you [renamed the template](getting-started.md#3-give-it-a-name), correct `HelloWobbly.netkan` first: the `homepage`, `repository` and `bugtracker` links under `resources:`, and the `$kref` line.

If you downloaded the ZIP, make an empty repo on GitHub. Then run `git init -b main`, `git add .`, `git commit -m "First version"`, `git remote add origin <your repo's address>` and `git push -u origin main` in the folder.

If `git commit` stops with `Author identity unknown`, give git a name and an e-mail address, then run the commit again:

```
git config --global user.name "Jo"
git config --global user.email "you@example.com"
```

Both are stored in every commit, which anyone can read in a public repo. To keep your address private, open **Settings > Emails** on GitHub, turn on **Keep my email addresses private**, and use the address shown there that ends in `@users.noreply.github.com`.

## Make a release and ask for a listing

1. Write a one-line description after `abstract:` in `HelloWobbly.netkan`. That file is your mod's entry in the catalog, and the template has filled in the rest.
2. Commit and push, then push a tag: `git tag v0.1.0` and `git push origin v0.1.0`. Use plain numbers, without endings such as `-beta`. GitHub builds the mod, makes a release with a zip for each edition, and tests your entry against it.
3. Open your repo's **Actions** tab. The run for `v0.1.0` gets a green check mark when the build and the entry test have passed.
4. Open the [NetKAN folder of CWAN-NetKAN](https://github.com/Wobbly-CWAN/CWAN-NetKAN/tree/main/NetKAN) and choose **Add file > Create new file**. If GitHub asks, click **Fork this repository**, which makes your own copy to change.
5. Name the file `HelloWobbly.netkan` and paste in the contents of yours.
6. Click **Commit changes...**, then **Propose changes**, then **Create pull request**. Click **Create pull request** once more on the form that opens.

On your first pull request the checks wait until we start them, so nothing happens at first. Once it's merged, players see your mod when they refresh CWAN. Later releases are picked up once a day.

## Getting listed for Game Pass

That pull request makes your mod available on Steam. A clean build doesn't prove that a mod works on Game Pass, so your mod isn't offered there until somebody has tried the Game Pass zip in the game. A maintainer then adds a line to your entry, and CWAN makes the Game Pass one from it. You still keep one file, and each player sees the version for their game. From then on your new releases reach Game Pass players without another check by us, so try the Game Pass zip before you release.

Your mod has to depend on ModdingToolkit for this. On Game Pass the toolkit is what keeps modded worlds apart from the player's Xbox saves.

To try it yourself, first let CWAN install ModdingToolkit for your Game Pass game:

1. In CWAN, click **Manage instances...**, pick **Wobbly Life (Xbox app)** and click **Add mods**.
2. CWAN explains what will change. Click **Add mods** again.
3. Wait for "Mods are on!". The [install guide](../install/#game-pass) says more about this.

Then use [the command that puts your mod in the game](getting-started.md#4-put-it-in-the-game), with `-p:Edition=GamePass` and the game's folder, usually `C:\XboxGames\Wobbly Life\Content`.

If you've tested it on Game Pass, say so in the pull request, with the game version. If you haven't, say that too.

## Icon and screenshots

Your mod can have a picture in the catalog; the template's README explains [icons and screenshots](https://github.com/Wobbly-CWAN/mod-template#icon-and-screenshots).
