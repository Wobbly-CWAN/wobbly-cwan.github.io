"""The words of /two-pcs/, "Play on two PCs at home". build.py's two_pcs_page() lays them out."""

TITLE = "Play on two PCs at home"

BODY = r"""<h1>Play on two PCs at home</h1>
<p class="intro">Play Football or Hide and seek together on two PCs in the same home. One Steam account is enough for both.</p>
<p>One PC opens the game. This page calls it the <b>host</b>. The <b>second PC</b> joins it over your home network, by typing the host's address.</p>
<nav aria-label="Contents"><p><b>On this page</b></p>
<ul>
<li><a href="#what-you-need">What you need</a></li>
<li><a href="#set-up-once">Set up once</a></li>
<li><a href="#each-time-on-the-host">Each time, on the host</a></li>
<li><a href="#each-time-on-the-second-pc">Each time, on the second PC</a></li>
<li><a href="#play">Play</a></li>
<li><a href="#afterwards">Afterwards</a></li>
<li><a href="#if-it-doesn-t-work">If it doesn't work</a></li>
<li><a href="#what-we-ve-tested">What we've tested</a></li>
</ul></nav>
<h2 id="what-you-need">What you need</h2>
<ul>
<li>Two PCs on the same home network, with Windows or Linux.</li>
<li>Wobbly Life 1.2 from Steam on both. Joining by address doesn't work with PC Game Pass or with Crossplay.</li>
<li><a href="../install/">CWAN</a> on both, with a modded instance. That's the copy of the game that CWAN makes for your mods.</li>
</ul>
<h2 id="set-up-once">Set up once</h2>
<h3 id="both-pcs">Both PCs</h3>
<p>Open CWAN. If "Update all" is yellow, press it, then press "Apply changes". Joining by address is part of Modding Toolkit, which CWAN already put into your modded instance. The second PC needs no other mods.</p>
<h3 id="the-host">The host</h3>
<ol>
<li>In CWAN, press "Install" on <a href="../mods/wobblyscript/">WobblyScript</a> and on <a href="../mods/wobblyscript-utilities/">WobblyScript-Utilities</a>, then press "Apply changes".</li>
<li>CWAN can't install the games themselves yet, so download three zip files from <a href="https://github.com/Wobbly-CWAN/ScriptPacks/releases">the ScriptPacks releases page</a>. Each one is under "Assets" in its own release:
<ul>
<li><b>Football:</b> the file that starts with <code>GameMode-Football</code></li>
<li><b>Hide and seek:</b> <code>GameMode-HideAndSeek</code></li>
<li><b>Game Manager,</b> which lets you vote on the next game: <code>ServerScript-GameManager</code></li>
</ul></li>
<li>In CWAN, choose File, then "Open instance folder". Open the folder <code>CWAN</code>, then <code>scripts</code>. If one of them isn't there, make it.</li>
<li>Unzip all three files into <code>scripts</code>. It then holds the folders <code>football</code>, <code>hide-and-seek</code> and <code>game-manager</code>, and each of them has a file called <code>wobblyscript.json</code> directly inside.</li>
<li>Find the host's address and write it down. It's four numbers with dots between them, and at home it often starts with 192.168 or 10.
<ul>
<li><b>Windows:</b> open Settings, then "Network &amp; internet", then the properties of the connection you use (Wi-Fi or Ethernet). Look for "IPv4 address".</li>
<li><b>Linux:</b> open a terminal, type <code>ip -4 -br addr</code> and press Enter. Find the line of your network connection, which says <code>UP</code>. Skip the one that starts with <code>lo</code>. The address is the part before the <code>/</code>.</li>
</ul></li>
</ol>
<h3 id="the-second-pc">The second PC</h3>
<p>When everything is installed, open the <b>Steam</b> menu at the top left of Steam and choose <b>Go Offline</b>. Steam lets one account play on one PC at a time. With the second PC offline, the two don't sign each other out.</p>
<h2 id="each-time-on-the-host">Each time, on the host</h2>
<ol>
<li>In CWAN, press the small arrow next to Play and choose <b>Steam Workshop</b>, not Crossplay. Steam's own Play button starts the game without mods.</li>
<li>Stay on the main menu and press <b>F6</b>. The <a href="../console/">console</a> opens. Type this and press Enter:<pre><code>transport directip</code></pre>It answers "Switched to direct IP." Press F6 again to close it.</li>
<li>Choose <b>Play World</b>, then <b>Custom Game</b>.</li>
<li>Under "Script packs", tick <b>Football</b>, <b>Hide and seek</b> and <b>Game Manager</b>. Then tick every box of these three that starts with "Allow".</li>
<li>Set <b>Starting game mode</b> to <b>Next game</b>. It comes from Game Manager and waits for the second player. Don't start with Football or Hide and seek: they need two players, and nobody can join before your world is open.</li>
<li>Press <b>Start</b>, then choose your world and your character. If the game asks about the tutorial, answer No.</li>
<li>If Windows asks whether Wobbly Life may use the network, allow it for private networks.</li>
<li>Go to a large, flat, open place, about 30 by 50 metres. The voting boards and the football pitch appear around you.</li>
</ol>
<h2 id="each-time-on-the-second-pc">Each time, on the second PC</h2>
<p>Wait until the host is in its world.</p>
<ol>
<li>Check that Steam is still offline. Then start the game from CWAN in the same way: the small arrow next to Play, then <b>Steam Workshop</b>.</li>
<li>On the main menu, press <b>F6</b>. Type <code>connect</code>, a space and the host's address, then press Enter. For example:<pre><code>connect 192.168.1.20</code></pre></li>
<li>If the game asks about the tutorial, answer No.</li>
</ol>
<h2 id="play">Play</h2>
<p>Once the second player is in, a board appears for each game. Walk to the board of the game you want. The game with the most votes starts, and when it's over you vote again. How each game works is on its own page: <a href="https://github.com/Wobbly-CWAN/ScriptPacks/blob/main/packs/football/README.md#how-to-play">Football</a>, <a href="https://github.com/Wobbly-CWAN/ScriptPacks/blob/main/packs/hide-and-seek/README.md#how-to-play">Hide and seek</a>.</p>
<ul>
<li><b>Change the game:</b> the host can pause, choose <b>Mods</b> and pick another game mode at any time.</li>
<li><b>More players:</b> a second player can join in split screen on the second PC, and gets a team too.</li>
<li><b>Leave and come back:</b> the second player can leave from the pause menu and join again with the same <code>connect</code> line.</li>
<li><b>Names:</b> with one Steam account, both PCs show the same player name.</li>
<li><b>Team colours:</b> a costume that covers the whole body hides most of the colour. Choose one that leaves more of your character showing.</li>
</ul>
<h2 id="afterwards">Afterwards</h2>
<ul>
<li><b>The host:</b> go back to the main menu, press F6, type <code>transport steam</code> and press Enter. Closing the game does the same. Until then, the game's own Host button also opens games by address, and friends can't join you through Steam.</li>
<li><b>The second PC:</b> the game switches back by itself. To use Steam online again, open the Steam menu and choose <b>Go Online</b>.</li>
</ul>
<h2 id="if-it-doesn-t-work">If it doesn't work</h2>
<ul>
<li><b>The console says "Direct IP isn't available".</b> The game most likely runs with Crossplay. Close it and choose Steam Workshop next to Play in CWAN.</li>
<li><b>The console says "Only on the main menu".</b> Leave your world first, then type the command again.</li>
<li><b>The second PC says "No answer from ...".</b> Check these:
<ul>
<li>The host is in its world, and you typed <code>transport directip</code> there before you opened it.</li>
<li>The host's address is still the same. It can change from one day to the next.</li>
<li>Both PCs are on the same network, not one of them on a guest Wi-Fi.</li>
<li>The host's firewall lets Wobbly Life through. The game uses UDP port 27015.</li>
</ul></li>
<li><b>There is no Custom Game button.</b> WobblyScript isn't installed in the game you started. Look in CWAN, and start the game from there.</li>
<li><b>The games aren't under "Script packs".</b> Check the folders from <a href="#the-host">the host's setup</a>. Unzipping can add one folder too many, such as <code>football\football</code>. Then start the game again.</li>
<li><b>No boards appear.</b> They come only when the second player is in. Check that "Next game" is the game mode, that all the "Allow" boxes are ticked, and that the host stands on flat, open ground.</li>
<li><b>Steam signs one PC out.</b> The second PC is online. Choose Go Offline there.</li>
</ul>
<p>Use this at home only, and don't open the port to the internet: the connection has no password and isn't encrypted. To play with friends somewhere else, see <a href="../friends/">Play with friends</a>. For other problems, see the <a href="../help/">Help page</a>.</p>
<h2 id="what-we-ve-tested">What we've tested</h2>
<p>We ran this twice with the Steam game and one Steam account, with a Linux PC as the host and a Windows PC joining. A test program pressed the buttons and typed the commands. Joining, the vote, both games, split screen on the second PC, and leaving and joining again all worked.</p>
<p>We haven't tried a Windows PC as the host, with the question from its firewall, or doing all the steps by hand, from installing the mods with CWAN to typing the commands.</p>"""
