"""The words of /worlds/, "Back up and move your worlds". build.py's worlds_page() lays them out."""

TITLE = "Back up and move your worlds"

BODY = r"""<h1>Back up and move your worlds</h1>
<p class="intro">This page is for Wobbly Life on a computer with mods from CWAN. It covers whole worlds, with everything your mods keep in them, and the things you made with Build Mode.</p>
<p>Your modded worlds are only on your computer. Steam Cloud and the Xbox cloud don't keep a copy of them.</p>
<p><b>Before you start, every time:</b> close Wobbly Life, then make a copy of what you're about to change. The game saves while it runs, and it can write over files you just put back.</p>
<nav aria-label="Contents"><p><b>On this page</b></p>
<ul>
<li><a href="#what-a-world-is-made-of">What a world is made of</a></li>
<li><a href="#where-your-worlds-are">Where your worlds are</a></li>
<li><a href="#back-up-your-worlds">Back up your worlds</a></li>
<li><a href="#restore-a-backup">Restore a backup</a></li>
<li><a href="#copy-a-world-into-another-place">Copy a world into another place</a></li>
<li><a href="#put-what-you-built-into-another-world">Put what you built into another world</a></li>
<li><a href="#move-to-another-computer">Move to another computer</a></li>
<li><a href="#start-building-over">Start building over</a></li>
<li><a href="#what-is-kept-and-what-isn-t">What is kept and what isn't</a></li>
<li><a href="#steam-cloud">Steam Cloud</a></li>
</ul></nav>
<h2 id="what-a-world-is-made-of">What a world is made of</h2>
<p>Each world has its own folder. World 2 is in the folder <code>SaveSlot_2</code>.</p>
<div class="mtable"><table>
<tr><th>In the folder</th><th>What it holds</th></tr>
<tr><td>The files that end in <code>.sav</code></td><td>The game's own part: your characters, money, clothes, houses, vehicles and missions</td></tr>
<tr><td>The folder <code>Mods</code></td><td>What your mods keep for this world</td></tr>
<tr><td><code>Mods\cwan.mapoverlay.island.wobblymap</code></td><td>Everything you built, moved, painted or deleted with Build Mode</td></tr>
<tr><td><code>Mods\backups</code></td><td>Older copies of your Build Mode file</td></tr>
</table></div>
<p>If you copy the whole <code>SaveSlot</code> folder, you have all of it.</p>
<p>These belong to the computer or the modded instance, not to a world: your key settings, your graphics settings, and the paints and things you used last in Build Mode.</p>
<h2 id="where-your-worlds-are">Where your worlds are</h2>
<h3 id="steam-on-windows">Steam on Windows</h3>
<ol>
<li>Press the Windows key and R.</li>
<li>Paste this and press Enter:<pre><code>%USERPROFILE%\AppData\LocalLow\RubberBandGames\Wobbly Life\CWAN</code></pre></li>
<li>Each folder with a long name of letters and numbers belongs to one modded instance. If there is more than one, find yours like this: in CWAN, open the instance and choose <b>Open instance folder</b>. Open the folder <code>CWAN</code> in it, then open <code>instance.json</code> with Notepad. The long name is next to <code>"id"</code>.</li>
<li>Open that folder, then <code>Save</code>, then the folder with a long number (your Steam ID), then <code>GameSaves</code>.</li>
</ol>
<p>The full path looks like this:</p>
<pre><code>...\Wobbly Life\CWAN\&lt;instance id&gt;\Save\&lt;your Steam ID&gt;\GameSaves\SaveSlot_2</code></pre>
<p>There is also a folder <code>Wobbly Life\Save</code>, outside <code>CWAN</code>. Those are your normal worlds, the ones without mods. The steps on this page never change anything in it.</p>
<h3 id="steam-on-linux">Steam on Linux</h3>
<p>The folders are the same, inside the folder that Steam made for the game. In the Steam library that holds Wobbly Life, open:</p>
<pre><code>steamapps/compatdata/1211020/pfx/drive_c/users/steamuser/AppData/LocalLow/RubberBandGames/Wobbly Life/CWAN</code></pre>
<p>The usual Steam library is <code>~/.local/share/Steam</code>.</p>
<h3 id="xbox-app-and-pc-game-pass">Xbox app and PC Game Pass</h3>
<p>Use the same steps as for Steam on Windows. The folder inside <code>Save</code> is called <code>DEVELOPER</code>, not a number:</p>
<pre><code>...\Wobbly Life\CWAN\&lt;id&gt;\Save\DEVELOPER\GameSaves\SaveSlot_2</code></pre>
<p>These are only your modded worlds. Your Xbox worlds are kept somewhere else, and this page doesn't touch them.</p>
<h2 id="back-up-your-worlds">Back up your worlds</h2>
<h3 id="backup-all-worlds-of-one-modded-instance">All worlds of one modded instance</h3>
<ol>
<li>Close Wobbly Life.</li>
<li>Open the folder with your instance's long name (see <a href="#where-your-worlds-are">Where your worlds are</a>). You see a folder called <code>Save</code>.</li>
<li>Copy the whole <code>Save</code> folder to a USB stick, another drive or your cloud storage.</li>
<li>Add the date to the name of the copy, for example <code>Save 2027-01-05</code>.</li>
</ol>
<p>Do this before you update the game, before you try a new mod, and after you've built something you want to keep.</p>
<h3 id="backup-one-world">One world</h3>
<p>Copy the world's <code>SaveSlot</code> folder in the same way. Write down which world it was.</p>
<h3 id="with-cwan-duplicate-the-instance">With CWAN: duplicate the instance</h3>
<p>This is for Steam only. Close the game. In CWAN, choose <b>File &gt; Manage instances...</b>, select your instance, press <b>Add</b> and choose <b>Duplicate this instance...</b>. The new instance has its own copy of all your worlds, with everything you built.</p>
<p>It's useful before you try something new. It isn't a full backup: it's on the same computer, so it's lost if the drive breaks. It also needs space for a second copy of the game, more than 2 GB.</p>
<h3 id="backups-that-are-made-for-you">Backups that are made for you</h3>
<ul>
<li><b>By the game:</b> each time it saves, it puts a zip of all your worlds in the folder next to your Steam ID, with <code>_Backups</code> at the end of its name (<code>DEVELOPER_Backups</code> for the Xbox app). The newest 20 are kept. The game saves every 5 minutes, so after about two hours of play the older ones are gone.</li>
<li><b>By Build Mode's helper mod, Map Overlay:</b> the first time you change something after you open a world, it copies your Build Mode file as it was before. It keeps the newest 5 copies, and the last copy of each day for 7 days.</li>
</ul>
<p>Both are on the same drive as your worlds, so make your own copies as well.</p>
<h2 id="restore-a-backup">Restore a backup</h2>
<h3 id="restore-all-worlds-of-one-modded-instance">All worlds of one modded instance</h3>
<ol>
<li>Close Wobbly Life.</li>
<li>Open the folder with your instance's long name.</li>
<li>Rename <code>Save</code> to <code>Save-old</code>. Don't delete it.</li>
<li>Copy your backup into the folder and name it <code>Save</code>.</li>
<li>Start the game with CWAN's <b>Play</b> button and check your worlds.</li>
</ol>
<h3 id="restore-one-world">One world</h3>
<p>This also works for a world you deleted, if you still have a backup with it.</p>
<ol>
<li>Close Wobbly Life.</li>
<li>Open <code>GameSaves</code>.</li>
<li>If the world's folder is there, for example <code>SaveSlot_2</code>, move it to another place, such as your desktop.</li>
<li>Copy <code>SaveSlot_2</code> from your backup into <code>GameSaves</code>.</li>
<li>Start the game and open World 2.</li>
</ol>
<p><b>From one of the game's zip files:</b> first copy the zip to your desktop and extract it there. The numbers in its name are the date and the second of the day. Inside is a folder <code>GameSaves</code> with your worlds. Use that as your backup in step 4.</p>
<p><b>Did you delete a world by accident?</b> Close the game right away and copy the <code>_Backups</code> folder to another place. Once there are 20 zips, every save removes the oldest one. In the Xbox app's version, a deleted world is also copied to <code>Save\CWAN-backups</code> first.</p>
<h3 id="only-what-you-built">Only what you built</h3>
<p>This puts an older version of your building back. Money, houses and missions stay as they are.</p>
<ol>
<li>Close Wobbly Life.</li>
<li>Open the world's <code>SaveSlot</code> folder, then <code>Mods</code>.</li>
<li>Move <code>cwan.mapoverlay.island.wobblymap</code> to another place, such as your desktop.</li>
<li>Open <code>backups</code>. The names end in a date and time: <code>20270105-183000</code> is 5 January 2027, 18:30:00. Copy the one you want into <code>Mods</code>.</li>
<li>Remove the date and the dot before it, so the name is exactly <code>cwan.mapoverlay.island.wobblymap</code>. If Windows warns about changing the end of the name, choose <b>Yes</b>.</li>
<li>Start the game and open the world.</li>
</ol>
<p>If the file gets damaged, Map Overlay opens the newest good copy by itself and tells you in the game. It keeps the damaged file in <code>Mods</code> too.</p>
<h2 id="copy-a-world-into-another-place">Copy a world into another place</h2>
<h3 id="the-same-world-twice">The same world twice</h3>
<ol>
<li>Close Wobbly Life.</li>
<li>Open <code>GameSaves</code> and find a number from 1 to 5 that has no <code>SaveSlot</code> folder yet.</li>
<li>Copy your world's folder, for example <code>SaveSlot_2</code>, and paste it in the same place.</li>
<li>Rename the copy to the free number, for example <code>SaveSlot_4</code>.</li>
<li>Start the game. World 4 is now a copy of World 2, and from here on they are separate.</li>
</ol>
<p>If all five are in use, make a backup of one and move it out of <code>GameSaves</code> first. The game only opens worlds 1 to 5.</p>
<h3 id="into-another-modded-instance">Into another modded instance</h3>
<p>Do the same, but paste the folder into the <code>GameSaves</code> folder of the other instance. Install the same mods there. If the other instance has an older version of the game, don't copy the world into it: an older game may not open newer worlds.</p>
<h2 id="put-what-you-built-into-another-world">Put what you built into another world</h2>
<p>This copies only your Build Mode changes. The other world keeps its own money, houses and missions.</p>
<ul>
<li><b>It replaces, it doesn't add.</b> Everything built or changed with Build Mode in the other world makes way for the new file.</li>
<li><b>Don't do this if you ever turned off mission protection</b> in the world you copy from. Changes to things that missions need would come along, and missions in the other world could stop working. Copy the whole world instead.</li>
</ul>
<ol>
<li>In the game, open the world you want to copy to at least once, wait until it has saved, and leave it. An empty world number doesn't work: the file would be put aside.</li>
<li>Close Wobbly Life.</li>
<li>Make a copy of the other world's <code>SaveSlot</code> folder.</li>
<li>In the world you copy from, open <code>Mods</code> and copy <code>cwan.mapoverlay.island.wobblymap</code>.</li>
<li>In the world you copy to, open <code>Mods</code>. If there's no such folder, make one with exactly that name. Paste the file, and choose to replace the old one if Windows asks.</li>
<li>Start the game and open that world.</li>
</ol>
<p>This only works for the island, where Build Mode works.</p>
<h2 id="move-to-another-computer">Move to another computer</h2>
<ol>
<li><b>On the old computer,</b> close Wobbly Life and copy your instance's <code>Save</code> folder to a USB stick or cloud storage.</li>
<li><b>On the new computer,</b> install Wobbly Life and CWAN. On Steam, create a modded instance. In the Xbox app's version, press <b>Add mods</b>.</li>
<li>Install the same mods as on the old computer, in the same versions or newer ones.</li>
<li>Start the game with CWAN's <b>Play</b> button, wait for the main menu, and close it. This makes the folders.</li>
<li>Open the new instance's <code>GameSaves</code> folder (see <a href="#where-your-worlds-are">Where your worlds are</a>). Its long name is different from the old one.</li>
<li>The new instance may already have worlds, copied from the normal game on that computer. Move any <code>SaveSlot</code> folders you want to replace to another place.</li>
<li>Copy the <code>SaveSlot</code> folders from your backup into <code>GameSaves</code>.</li>
<li>Start the game and check your worlds.</li>
</ol>
<p><b>Another Steam account:</b> the folder with the long number is different for each account. Copy the <code>SaveSlot</code> folders into the folder of the account that plays, and leave the number as it is. We haven't tried this with a second account, so keep your backup.</p>
<p><b>Between Windows and Linux:</b> use the same steps for the Steam version. We tried this from Linux to Windows. The other direction uses the same files, but we haven't tried it.</p>
<p><b>Between Steam and the Xbox app:</b> don't copy whole worlds. We haven't checked that one version can open the other's worlds. Your Build Mode file can move by itself: follow <a href="#put-what-you-built-into-another-world">Put what you built into another world</a>.</p>
<p>After the move, each computer has its own copy. What you do on one doesn't show up on the other.</p>
<h3 id="if-the-other-computer-doesn-t-have-the-mods">If the other computer doesn't have the mods</h3>
<p>The world still opens, with your money, houses and missions. What you built isn't shown, and things you moved or deleted are back in their old places. Your Build Mode file stays in the world's folder, so everything is back when you install Map Overlay and Build Mode.</p>
<p>If the mods are older than the ones you built with, some things may not show up. They stay in the file. If the game says "Made with a newer version", update your mods. Until then you can't build in that world, and nothing in the file is changed.</p>
<h2 id="start-building-over">Start building over</h2>
<p>This puts the island back as the game made it, in one world. The rest of the world stays.</p>
<ol>
<li>Close Wobbly Life.</li>
<li>Open the world's <code>SaveSlot</code> folder, then <code>Mods</code>.</li>
<li>Move <code>cwan.mapoverlay.island.wobblymap</code> to another place, such as your desktop.</li>
<li>Open <code>backups</code> and move every file whose name starts with <code>cwan.mapoverlay.island.wobblymap</code> there too. If you leave them, Map Overlay brings your building back from the newest one.</li>
<li>Start the game and open the world.</li>
</ol>
<p>To get your building back, put the first file in <code>Mods</code> again.</p>
<h2 id="what-is-kept-and-what-isn-t">What is kept and what isn't</h2>
<div class="mtable"><table>
<tr><th>When you</th><th>What happens to your modded worlds</th></tr>
<tr><td>Delete a world in the game</td><td>It's gone, with everything built in it. Look in the backups that were made for you.</td></tr>
<tr><td>Uninstall Build Mode or Map Overlay</td><td>They stay. What you built is hidden until you install both again.</td></tr>
<tr><td>Choose <b>Remove all mods...</b> (Xbox app)</td><td>They stay on the computer and come back when you add mods again.</td></tr>
<tr><td>Choose <b>Remove from list</b> in CWAN</td><td>They stay in their folder.</td></tr>
<tr><td>Create a new modded instance (Steam)</td><td>It starts with a copy of your normal worlds, not your modded ones.</td></tr>
<tr><td>Move an instance to another game version in CWAN</td><td>They stay. CWAN first makes a copy of them in the same folder, with <code>rollback</code> in its name.</td></tr>
<tr><td>Reset Windows or change the computer</td><td>They're lost unless you made a backup somewhere else.</td></tr>
</table></div>
<p>Leave ModdingToolkit installed on Steam. It keeps your modded worlds apart from your normal ones.</p>
<h2 id="steam-cloud">Steam Cloud</h2>
<p>Steam Cloud only looks after your normal worlds. It doesn't save the worlds of a modded instance, and it can't change them.</p>
<p>When you press <b>Play</b>, CWAN backs up your normal Steam worlds if they changed since the last backup. That backup doesn't include your modded worlds.</p>
<p>That's why this page has no steps for copying a modded world into the normal game. Steam Cloud could replace the files there, or send them to your other computers. If your normal worlds are the ones that changed, read <a href="../steam-cloud/">Steam Cloud and your worlds</a>.</p>
<p>To read or make Build Mode files yourself, see the <a href="https://github.com/Wobbly-CWAN/MapOverlay/blob/main/docs/map-format.md">map file format</a> (for developers).</p>"""
