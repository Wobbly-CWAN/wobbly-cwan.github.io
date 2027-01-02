"""The words of the install guide and the Help page. LAYOUT and HELP_LAYOUT say where each one goes; build.py's
install_page() and help_page() lay them out.

Tokens: {pic:slot} is a picture slot, {draw:name} one of DRAWINGS, {download} the download button, {release} the
releases page, {windows_file} and {linux_file} the files themselves, {blocked} the help line that only holds while
the app is unsigned. {next} marks a sentence to read again when the next client
ships; it never reaches the page.
"""

WRITTEN_FOR = "1.36.5-cwan.14"

def version_warning(client_version):
    """The guide quotes one client's buttons. A warning only: the nightly build mustn't stop on a release."""
    if client_version != WRITTEN_FOR:
        return (f"warning: the install guide was written for {WRITTEN_FOR}, the client is {client_version}: "
                "check the {next} places in tools/site/guide.py")


# slot: alt text. The files are named in data/site.yml under guide_pictures and live in media/guide/.
PICTURES = {
    "win-sac": "The Windows message that Smart App Control blocked an app",
    "linux-terminal": "A terminal with the command mono cwan-mono.exe",
    "first-games": "The Manage instances window with the games CWAN found and the Create modded instance button at the top right",
    "steam-copy": "The Create modded instance window, with the Create instance button and Options below it",
    "gp-add-mods": "The Add mods window for the Xbox app version, with its Add mods button",
    "gp-mods-on": "The CWAN message that says Mods are on!",
    "pick-tick": "The CWAN window with mods as tiles. Build Mode and Disasters are in the queue at the right, above the Apply changes button",
    "pick-apply": "The queue with two mods to install and the Apply changes button below it",
    "play-button": "The Play button at the top of the CWAN window",
    "play-ingame": "The mods menu inside Wobbly Life",
    "update-all": "The CWAN window with the Update all button in yellow and two mods that have a new version",
    "whats-new": "A mod's page in CWAN, with What's new in version 1.2.0 and the Update button",
    "steam-remove": "The Manage instances window with the Open folder choice for a modded instance",
    "gp-remove-all": "The File menu with Remove all mods",
}

# Drawings that stand where there is no real picture: name: (label, svg contents) on a 360 by 220 canvas. The blue
# box keeps Windows' colours; the other two follow the theme.
_RING = 'fill="none" stroke="#ff5d5d" stroke-width="5"'
_BLUE = ('<rect width="360" height="220" rx="6" fill="#0a5fb4"/>'
         '<g fill="#fff" font-size="18"><text x="24" y="48" font-size="23">Windows protected your PC</text>'
         '<text x="24" y="100" text-decoration="underline">More info</text></g>')


def _button(x, words):
    return (f'<rect x="{x}" y="162" width="124" height="36" fill="none" stroke="#fff" stroke-width="2"/>'
            f'<text x="{x + 62}" y="186" fill="#fff" font-size="18" text-anchor="middle">{words}</text>')


DRAWINGS = {
    "find-file": ("The downloads arrow at the top right of a browser",
                  '<rect x="2" y="2" width="356" height="216" rx="14" fill="var(--bg)" stroke="currentColor" stroke-width="3"/>'
                  '<path d="M2 62h356" stroke="currentColor" stroke-width="3"/>'
                  '<rect x="18" y="18" width="260" height="28" rx="14" fill="var(--panel)" stroke="var(--tline)" stroke-width="2"/>'
                  '<path d="M320 20v20m-9-9l9 9 9-9M309 45h22" fill="none" stroke="currentColor" stroke-width="3.5" '
                  'stroke-linecap="round" stroke-linejoin="round"/>'
                  f'<circle cx="320" cy="32" r="23" {_RING}/>'
                  '<rect x="92" y="78" width="250" height="68" rx="10" fill="var(--panel)" stroke="currentColor" stroke-width="2"/>'
                  '<path d="M110 92h20l10 10v30h-30z" fill="none" stroke="currentColor" stroke-width="2.5"/>'
                  '<text x="154" y="119" fill="currentColor" font-size="18">cwan-windows.exe</text>'),
    "double-click": ("Double-click cwan-windows.exe",
                     '<path d="M70 24h66l30 30v102H70z" fill="var(--panel)" stroke="currentColor" stroke-width="4" '
                     'stroke-linejoin="round"/>'
                     '<path d="M136 24v30h30" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/>'
                     '<text x="118" y="194" fill="currentColor" font-size="20" text-anchor="middle">cwan-windows.exe</text>'
                     '<path d="M138 100v52l13-12 9 21 11-5-9-20h18z" fill="var(--panel)" stroke="currentColor" '
                     'stroke-width="3.5" stroke-linejoin="round"/>'),
    "smartscreen-1": ("The Windows warning, with More info marked",
                      _BLUE + f'<ellipse cx="63" cy="94" rx="56" ry="22" {_RING}/>' + _button(212, "Don't run")),
    "smartscreen-2": ("The same warning, with Run anyway marked",
                      _BLUE + _button(70, "Run anyway") + _button(212, "Don't run")
                      + f'<rect x="62" y="154" width="140" height="52" rx="14" {_RING}/>'),
}


def drawing(name):
    label, inner = DRAWINGS[name]
    return (f'<figure class="gdraw"><svg viewBox="0 0 360 220" role="img" aria-label="{label}">{inner}</svg>'
            '<figcaption>A drawing. Yours may look a little different.</figcaption></figure>')


TITLE = "Get CWAN and your first mods"

INTRO = """<p class="intro">CWAN is a small app that puts mods into Wobbly Life for you. This page shows you each step, from the download to your first modded game. You need Wobbly Life on a PC and an internet connection.</p>
<p>Want to know more first? Read <a href="../parents/">what CWAN does on your computer</a>.</p>"""

BLOCKED = """<li><b>Windows won't let me start CWAN.</b> See <a href="../install/#windows-warning">the blue box</a> and <a href="../install/#smart-app-control">no "Run anyway" button</a> in step 1 of the install guide.</li>
"""

# (id, only while unsigned, html)
SECTIONS = [
    ("windows", False, """<ol>
<li>Press the button. Your browser downloads one file, cwan-windows.exe.
<p>{download}</p></li>
<li>Follow the steps below.</li>
</ol>"""),
    ("downloaded", False, """<ol>
<li><b>Find the file.</b> Open your browser's downloads, the arrow at the top right. The file is called cwan-windows.exe.{draw:find-file}</li>
<li><b>If your browser asks whether to keep the file,</b> choose "Keep". It asks because CWAN is new and not many people have downloaded it yet.</li>
<li><b>Move it to its own folder,</b> for example Documents\\CWAN. Leave it there afterwards, because the shortcuts CWAN makes point to it.</li>
<li><b>Double-click the file to start CWAN.</b>{draw:double-click}</li>
<li><b>Windows may show a blue warning.</b> The next part explains it.</li>
</ol>
<p>Nothing downloaded? <a href="{windows_file}">Download it again</a>, or get the file from <a href="{release}">our GitHub page</a>.</p>"""),
    ("windows-warning", True, """<p>The first time you start it, Windows may show a blue box: "Windows protected your PC".</p>
<ol>
<li>Click "More info".{draw:smartscreen-1}</li>
<li>Click "Run anyway".{draw:smartscreen-2}</li>
</ol>
<p><b>Why it appears:</b> Windows shows this for apps that have no paid signature and that few people have downloaded. CWAN has no signature yet. It doesn't mean Windows found something harmful.</p>
<p><b>To be safe,</b> get CWAN only from this site or our GitHub page. All of its code is public, and the <a href="{release}">release page</a> has a SHA256SUMS file to check the download with.</p>"""),
    ("smart-app-control", True, """<p>Some Windows 11 PCs, mostly newer ones, have a setting called Smart App Control switched on. It can block apps that have no signature, and Microsoft says there's no way to let a single app through.</p>{pic:win-sac}
<p>There are two ways:</p>
<ul>
<li>Wait. Once CWAN has a signature, Smart App Control will let it through. We'll say so on this page.</li>
<li>Turn Smart App Control off: open Windows Security, then "App &amp; browser control", then "Smart App Control settings". It protects the whole PC, not just against CWAN, so think about it first. With recent Windows updates it can be switched back on later. Without them, switching it back on can mean resetting Windows.</li>
</ul>
<p>We know this is a poor answer. A signature is the real fix.</p>"""),
    ("linux", False, """<p>Wobbly Life runs on Linux through Steam and Proton, and CWAN works with that. The Xbox app version is Windows only.</p>
<ol>
<li>Install Mono, the program that runs CWAN on Linux, together with its WinForms package. Your distribution's package manager has both.</li>
<li>Download <a href="{linux_file}">cwan-mono.exe</a>. The name ends in .exe, but this is the Linux file.</li>
<li>Open a terminal in the folder where you saved it and type:
<pre><code>mono cwan-mono.exe</code></pre>{pic:linux-terminal}</li>
<li>There's nothing to set up in Steam. CWAN starts the modded game through Proton by itself, and starts Steam first if it isn't running. One thing has to be true: you've started Wobbly Life from Steam at least once on this computer.</li>
</ol>
<p>Is your Steam a Flatpak? CWAN doesn't look there. If it says it couldn't find Wobbly Life, press "Find it myself...". If it shows a list of games, press "Add", then "Find another base game...". Then pick the file called "Wobbly Life.exe" in the game's folder.</p>"""),
    ("first-start", False, """<p>The first time, CWAN looks for Wobbly Life on your computer. If it finds one game from Steam, it opens the window "Create modded instance" at once. Otherwise you see "Manage instances", a list of the games it found. CWAN calls each of them a "base game".{next}</p>
<p>If you see the list, click your game if it isn't blue already. What happens next depends on where your game comes from.</p>{pic:first-games}"""),
    ("steam", False, """<ol>
<li>If you see the list, pick "Wobbly Life (Steam)" and press "Create modded instance..." at the top right. If the window "Create modded instance" is open already, go to step 2. A modded instance is a separate copy of the game for your mods.{next}</li>
<li>Press "Create instance". CWAN also puts a "Wobbly Life (modded)" icon on your desktop and in the Start menu (on Linux, the applications menu). To change the name or the folder, or to leave out the icon, press "Options" first.{next}{pic:steam-copy}</li>
<li>Wait while CWAN copies the game. It can take a few minutes. The window says how much space the copy needs and how much you have.</li>
<li>CWAN then adds two helpers to the instance, BepInEx and Modding Toolkit, and fetches the list of mods. You need to be online for this. The list of mods opens by itself. The line at the bottom left then says "Wobbly Life is ready for mods. Choose the ones you want."{next}</li>
</ol>
<p>What you end up with: a second Wobbly Life in its own folder, and the mods go into that one. The game Steam installed isn't touched. Steam keeps updating it, and Steam's own Play button still starts it without mods.</p>
<p>Your worlds: the instance starts with a copy of your saved worlds. After that the two games keep their worlds apart. The instance's worlds stay on this computer; Steam Cloud doesn't sync them.</p>"""),
    ("game-pass", False, """<ol>
<li>Pick "Wobbly Life (Xbox app)" and press "Add mods".{next}</li>
<li>CWAN explains what will happen. Press "Add mods" again.{pic:gp-add-mods}</li>
<li>When it says "Mods are on!", you're ready to pick mods.{pic:gp-mods-on}</li>
</ol>
<p>This version of the game can't be copied, so the mods go into the game you already have. Good to know:</p>
<ul>
<li>Everyone who plays Wobbly Life on this computer gets the mods.</li>
<li>With mods on, you start with an empty list of worlds. Your normal worlds are safe: they come back when you remove the mods, and the worlds you made with mods are kept too.</li>
<li>Worlds made with mods stay on this computer. They aren't saved to your Xbox account.</li>
<li>Not every mod has a version for the Xbox app. On the Mods page, press "PC Game Pass" to see the ones that do.</li>
<li>It works on a Windows PC, not on an Xbox console.</li>
</ul>"""),
    ("not-found", False, """<p>Check that Wobbly Life is installed in Steam or the Xbox app, start the game once, close it, then press "Look again". If the game is in an unusual place, press "Find it myself..." and pick the file called "Wobbly Life.exe" in the game's folder.</p>"""),
    ("pick-mods", False, """<p>Now you see the mods as tiles with pictures.{next} Not sure what to pick? Look around the <a href="../mods/">Mods page</a> first, or press "Details" on a tile to read more about that mod.</p>
<ol>
<li>Press "Install" on every mod you'd like. Each one goes into the list called "Queue" at the right. Changed your mind? Press "Undo".{next}{pic:pick-tick}</li>
<li>Press "Apply changes" under the queue.{next}{pic:pick-apply}</li>
<li>CWAN may show a page with extra mods that go well with yours. Leave the ticks as they are and press "Continue".{next}</li>
<li>Wait while CWAN downloads and installs the mods. When it's finished, the tiles come back and the line at the bottom left says "Your mods are installed."{next}</li>
</ol>
<p>"Install" adds a mod to the queue. Nothing changes in your game until you press "Apply changes".</p>
<p>Some mods need helper mods, such as Map Overlay for Build Mode. CWAN adds those by itself and lists them in the queue under "These come along". A few helpers, such as BepInEx and Modding Toolkit, are installed already. Leave those in.</p>
<p>Would you rather have a plain list? Press "Table" above the tiles. There you tick the box in front of a mod instead of pressing "Install".</p>"""),
    ("play", False, """<p>Press "Play" in CWAN.</p>{pic:play-button}
<p>The button changes to "Playing..." and the game starts with your mods. If Steam isn't open, CWAN starts it first, so it takes a little longer.</p>
<ul>
<li>On Steam, always start the modded game from CWAN's Play button or from the "Wobbly Life (modded)" shortcut. Steam's own Play button starts the game without mods.</li>
<li>On the Xbox app version, the first start with mods takes a minute or two, and you need to be online for it. The screen may stay black for a while. That's normal, so don't close it. Later starts are faster.</li>
</ul>
<p>In the game, press F2 to open the mods menu.</p>{pic:play-ingame}
<h4>In the game</h4>
<ul>
<li>F2 opens the mods menu, which lists every mod with settings.</li>
<li>F6 opens the <a href="../console/">console</a>, where you can type commands.</li>
<li>To play online with others, see <a href="../friends/">Play with friends</a>.</li>
<li>Each mod's page on the <a href="../mods/">Mods page</a> says how to use it.</li>
</ul>"""),
    ("update", False, """<ol>
<li>Open CWAN. It fetches the newest list of mods by itself when it starts. If CWAN has been open for a long time, press "Refresh".</li>
<li>If any of your mods has a new version, the "Update all" button turns yellow and shows how many. Press it, and the updates go into the queue.{next}{pic:update-all}
<p>Want to see what changed first? Click the mod's picture.{next}</p>{pic:whats-new}</li>
<li>Close the game if it's open, then press "Apply changes".{next}</li>
</ol>
<p>When a new version of the app is out, CWAN shows a bar at the top of its window that says "A new CWAN is out." Press "Open the download page", download the new file, close CWAN and open the new one. Your mods, your modded game and your worlds stay. Then delete the old file and keep the new one where it is.{next}</p>
<p>When Wobbly Life gets an update: on Steam your modded instance stays on the old game version, so your mods keep working, and CWAN offers an upgrade when you're ready. On the Xbox app the game updates by itself, and some mods may stop working until their makers update them.</p>"""),
    ("normal-game", False, """<p><b>On Steam:</b> open Steam and press Play there, or press the small arrow next to Play in CWAN and choose "Play without mods". Both start your normal game.{next} To play with mods again, press Play in CWAN.</p>
<p>The normal game and the modded instance each keep their own worlds. A house you buy in the modded instance isn't in the normal game, but it's still there the next time you play with mods.</p>
<p><b>On the Xbox app:</b> the mods are in the game itself, so you need to remove them first. See <a href="../help/#remove-everything">Remove CWAN and all mods</a>. Your normal worlds then come back.</p>"""),
    ("remove-a-mod", False, """<ol>
<li>Press "Remove" on the mod's tile. The "Installed" button above the tiles shows only the mods you have.{next}</li>
<li>Close the game if it's open, then press "Apply changes". The line at the bottom left says which mod was removed and how many are still installed.{next}</li>
</ol>
<p>CWAN may ask about folders that still have files in them, such as a mod's settings. If you're not sure, press "Keep All". They do no harm.</p>"""),
    ("remove-everything", False, """<h4>On Steam</h4>
<ol>
<li>In CWAN, press "Manage instances..." at the top.{next}</li>
<li>Right-click your modded instance and choose "Open folder". A folder opens.{next}{pic:steam-remove}</li>
<li>Close CWAN, then delete that folder.</li>
<li>Delete the "Wobbly Life (modded)" shortcut if you have one, and the CWAN file you downloaded.</li>
</ol>
<p>The game Steam installed was never changed, so there's nothing to undo there. Worlds you made in the modded instance are saved in a different place and stay on the computer.</p>
<h4>On the Xbox app (PC Game Pass)</h4>
<ol>
<li>If you made or added Lua script packs yourself, update CWAN to 1.36.5-cwan.13 or newer first. From that version on, the next step keeps your packs. Older versions delete them. A repair or a reinstall in the Xbox app can still delete everything in the game's folder, so keep a copy of your packs somewhere else.</li>
<li>In CWAN, choose File, then "Remove all mods...".{pic:gp-remove-all}</li>
<li>Say yes when CWAN asks.</li>
<li>Delete the CWAN file if you don't want it any more.</li>
</ol>
<p>The game goes back to normal and your usual worlds show up again. The worlds you made with mods are kept, in case you add mods again later.</p>"""),
    ("help", False, """<ul>
<li><b>My mods aren't in the game.</b> If the mods are still in CWAN's queue, press "Apply changes" to install them. On Steam, start the game with CWAN's Play button, because Steam's own Play button starts it without mods.</li>
<li><b>An install failed.</b> CWAN puts everything back the way it was, so your game and your worlds are fine. Check that you're online and try again. If it still fails, pick one mod at a time to find the one that causes it.</li>
<li><b>My worlds are gone.</b> They're still on your computer. The modded game keeps its own worlds, apart from your normal ones. On Steam, start the game from Steam to see your normal worlds. On the Xbox app, they come back when you remove the mods. To copy, restore or move your modded worlds, see <a href="../worlds/">Back up and move your worlds</a>.</li>
<li><b>My normal worlds are older than they were.</b> Steam Cloud may have replaced them. See <a href="../steam-cloud/">Steam Cloud and your worlds</a>.</li>
<li><b>CWAN says "Steam didn't start".</b> Open Steam yourself and log in, then press Play again.</li>
<li><b>On Linux, CWAN says the game "hasn't run under Proton on this computer yet".</b> Start Wobbly Life once from Steam, close it, then press Play in CWAN again.</li>
<li><b>CWAN says Wobbly Life is already running.</b> Close the game first, the one from Steam too, then press Play again.</li>
{blocked}</ul>
<p>Still stuck? <a href="#send-a-log">Copy the two logs</a>, then ask in our <a href="https://github.com/orgs/Wobbly-CWAN/discussions">Discussions on GitHub</a>. Other players and the people who make the mods read them.</p>
<p>Found a bug? If CWAN itself breaks, <a href="https://github.com/Wobbly-CWAN/CWAN/issues">report it here</a> and say which version you have (in CWAN: Help, then About). If one mod misbehaves, open that mod's page on the <a href="../mods/">Mods page</a> and press "Report a problem".</p>
<p>Writing on GitHub needs a free account, and GitHub asks you to be 13 or older. Other ways to reach us are on the <a href="../contact/">Contact page</a>.</p>"""),
    ("send-a-log", False, r"""<p>The game writes down what happens in two files, called logs. Copy both <b>before you start the game again</b>, because the next start replaces them.</p>
<ol>
<li><b>LogOutput.log.</b> In CWAN, choose File, then "Open instance folder". Open the folder called "BepInEx" and copy LogOutput.log to your desktop.</li>
<li><b>Player.log on Windows</b> (Steam and PC Game Pass). Press the Windows key and R, paste this, press Enter and copy Player.log:
<pre><code>%USERPROFILE%\AppData\LocalLow\RubberBandGames\Wobbly Life</code></pre></li>
<li><b>Player.log on Linux.</b> It's in your Steam library, here:
<pre><code>steamapps/compatdata/1211020/pfx/drive_c/users/steamuser/AppData/LocalLow/RubberBandGames/Wobbly Life/Player.log</code></pre></li>
<li>Add both files to your report, and say what you did and what happened. The <a href="../contact/#broken">Contact page</a> says where to send it.</li>
</ol>
<p><b>Look through the files before you post them.</b> They can contain your Windows name and players' names.</p>"""),
]

NOTE = """<p class="gnote"><b>Mods only work on the PC game.</b> That means Wobbly Life from Steam, on Windows or Linux, or from the Xbox app (PC Game Pass) on Windows. Consoles (Xbox, PlayStation, Nintendo Switch), phones and tablets can't be modded. Game Pass on a console or through cloud gaming can't either: CWAN needs the game's files on your own PC.</p>"""

DONE = """<p class="gdone">That's it, you're playing with mods. To update or remove them, or if something goes wrong, see the <a href="../help/">Help page</a>.</p>"""

# The page under the intro, card by card: (kind, id, number, title, parts). Kinds: "step" is a numbered step,
# "head" a plain heading, "later" a part without a number, "moved" a part that is on the Help page now. A part is one of ("body", id), ("note",),
# ("tabs", group, label, [(panel id, tab label, panel title, parts)]), ("box", id, title), ("fold", id, title),
# ("next", target id, words) and ("done",). A body's id is its SECTIONS id; box, fold and body go when the
# section holds only while the app is unsigned and it is signed.
LAYOUT = [
    ("step", "get-cwan", 1, "Get and install CWAN", [
        ("note",),
        ("tabs", "os", "Your computer", [
            ("windows", "Windows", "On Windows", [
                ("body", "windows"),
                ("box", "downloaded", "After the download"),
                ("box", "windows-warning", 'The blue "Windows protected your PC" box'),
                ("fold", "smart-app-control", 'No "Run anyway" button?')]),
            ("linux", "Linux", "On Linux", [("body", "linux")])]),
        ("next", "first-start", "Next: Step 2, first start")]),
    ("step", "first-start", 2, "First start", [
        ("body", "first-start"),
        ("tabs", "edition", "Where your game is from", [
            ("steam", "Steam", "Wobbly Life from Steam", [("body", "steam")]),
            ("game-pass", "PC Game Pass", "Wobbly Life from the Xbox app (PC Game Pass)", [("body", "game-pass")])]),
        ("fold", "not-found", "CWAN says it can't find the game"),
        ("next", "pick-mods", "Next: Step 3, pick your mods")]),
    ("step", "pick-mods", 3, "Pick your mods", [("body", "pick-mods"), ("next", "play", "Next: Step 4, play")]),
    ("step", "play", 4, "Play", [("body", "play"), ("done",)]),
    ("head", "later", None, "Later on", []),
    ("later", "normal-game", None, "Play the normal game", [("body", "normal-game")]),
    # Parts that are on the Help page now. Their old addresses keep working: the heading and a link stay here.
    ("moved", "update", None, "Update your mods", []),
    ("moved", "remove-a-mod", None, "Remove one mod", []),
    ("moved", "remove-everything", None, "Remove CWAN and all mods", []),
    ("moved", "help", None, "Something went wrong", []),
]

HELP_TITLE = "Help"

HELP_INTRO = """<p class="intro">Find what you see below, then follow the steps. To set up CWAN for the first time, use the <a href="../install/">install guide</a>.</p>"""

# The same kinds of card as LAYOUT. The ids of the parts that came from the install guide are unchanged.
HELP_LAYOUT = [
    ("later", "help", None, "Something went wrong", [("body", "help")]),
    ("later", "send-a-log", None, "Send us a log", [("body", "send-a-log")]),
    ("later", "update", None, "Update your mods", [("body", "update")]),
    ("later", "remove-a-mod", None, "Remove one mod", [("body", "remove-a-mod")]),
    ("later", "remove-everything", None, "Remove CWAN and all mods", [("body", "remove-everything")]),
]
