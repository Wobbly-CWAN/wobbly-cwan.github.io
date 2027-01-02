"""The words of /two-pcs/, "Play on two PCs at home". build.py's two_pcs_page() lays them out."""

TITLE = "Play on two PCs at home"

BODY = r"""<h1>Play on two PCs at home</h1>
<p class="intro">Play Football or Hide and seek together on two PCs in the same home. One Steam account is enough for both.</p>
<p>One PC opens the game. This page calls it the <b>host</b>. The <b>second PC</b> joins it over your home network, by typing the host's address.</p>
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
<p>The games are mods in CWAN, and only the host needs them.</p>
<ol>
<li>In CWAN, press "Install" on these three:
<ul>
<li><a href="../mods/gamemode-football/">GameMode-Football</a></li>
<li><a href="../mods/gamemode-hideandseek/">GameMode-HideAndSeek</a></li>
<li><a href="../mods/serverscript-gamemanager/">ServerScript-GameManager</a>, which lets you vote on the next game</li>
</ul></li>
<li>Press "Apply changes". CWAN adds WobblyScript and WobblyScript-Utilities, which the games need. It also offers <a href="../mods/mapoverlay/">Map Overlay</a>. Leave it ticked: the games' maps and the vote's field need it.</li>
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
<li>Under "Script packs", tick <b>Football</b>, <b>Hide and seek</b> and <b>Game Manager</b>. Then tick every box of these three that starts with "Allow", including the ones for loading maps.</li>
<li>Set <b>Starting game mode</b> to <b>Next game</b>. It comes from Game Manager and waits for the second player.</li>
<li>Press <b>Start</b>, then choose your world and your character. If the game asks about the tutorial, answer No.</li>
<li>If Windows asks whether Wobbly Life may use the network, allow it for private networks.</li>
</ol>
<h2 id="each-time-on-the-second-pc">Each time, on the second PC</h2>
<p>Wait until the host is in its world.</p>
<ol>
<li>Check that Steam is still offline. Then start the game from CWAN in the same way: the small arrow next to Play, then <b>Steam Workshop</b>.</li>
<li>On the main menu, press <b>F6</b>. Type <code>connect</code>, a space and the host's address, then press Enter. For example:<pre><code>connect 192.168.1.20</code></pre></li>
<li>If the game asks about the tutorial, answer No.</li>
</ol>
<h2 id="play">Play</h2>
<p>Once the second player is in, everybody is moved to the vote's field, a disco floor with one lane for each game and map. Walk into the lane you want. The game with the most votes starts, and when it's over you vote again. How each game works is on its own page: <a href="https://github.com/Wobbly-CWAN/GameMode-Football/blob/main/packs/football/README.md#how-to-play">Football</a>, <a href="https://github.com/Wobbly-CWAN/GameMode-HideAndSeek/blob/main/packs/hide-and-seek/README.md#how-to-play">Hide and seek</a>.</p>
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
<li><b>The games aren't under "Script packs".</b> Check in CWAN that they're installed, with nothing left waiting for "Apply changes". Then start the game again.</li>
<li><b>No vote starts.</b> It needs the second player. Check that "Next game" is the game mode, that all the "Allow" boxes are ticked and that Map Overlay is installed: without it, Football and Hide and seek aren't in the vote.</li>
<li><b>Mats appear in front of the host instead of the disco floor.</b> The vote's map didn't load. Check that the boxes for loading maps are ticked and that nobody is building or has the Map Editor open. You can vote on the mats too, with the host on flat, open ground.</li>
<li><b>Steam signs one PC out.</b> The second PC is online. Choose Go Offline there.</li>
</ul>
<p>Use this at home only, and don't open the port to the internet: the connection has no password and isn't encrypted. To play with friends somewhere else, see <a href="../friends/">Play with friends</a>. For other problems, see the <a href="../help/">Help page</a>.</p>
<h2 id="what-we-ve-tested">What we've tested</h2>
<p>We tried this with the Steam game and one Steam account, with a Linux PC as the host and a Windows PC joining. A test program pressed the buttons and typed the commands. With Football 1.2.0, Hide and seek 1.2.0 and Game Manager 1.1.0, the second PC had no mods of ours: it voted on the disco floor, scored in Football and was moved to Hide and seek's Swimming Pool map. Split screen on the second PC, and leaving and joining again, were tried with the first versions of the games.</p>
<p>We haven't tried a Windows PC as the host, with the question from its firewall, or a person going through all the steps on this page.</p>"""
