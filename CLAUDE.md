# guides.10boot.com

Text guides for Old School RuneScape that should rank in Google. Wiki-like in layout, but tailored and structured instead of an information dump.

## Adding a guide

Whenever a guide is written in the project, it is published here too:

1. Copy `guides/_template.md` to `guides/<web-address>.md` and fill in everything. `guides/brutus.md` is the model.
2. Look up every number (levels, max hits, drop rates) and list the pages used under `sources`. They are a record for whoever edits the guide and aren't shown on the site. Say what couldn't be confirmed instead of guessing.
3. If 10Boot has a video on the subject, add it under `video` and keep the advice consistent with it. The videos are in `src/data/feed.json` of the 10boot-website repository.
4. Link to other guides where it helps, as `[Scurrius](/scurrius/)`, and add a link back from those.
5. Run `pip install -r requirements.txt` and `python3 src/build.py`. It stops with a list of fixes if the format is broken.
6. Commit to `main`. GitHub publishes it. The menu, home page, category page, Contents list, sitemap, mechanic diagrams and Google data are all made from the guide file.

Changing a guide: update the text and the `updated` date. Don't rename the file, because that changes its web address.

## Boss finder

`/boss-finder/` looks up a player on Wise Old Man, shows six PvM skill bars and suggests bosses. Its files are in `src/finder/`: `bosses.js` is the data, `pick.js` the rules, and `node src/finder/test.js` shows what made-up players are told.

- When a boss guide is added, its "Read the Guide" button appears by itself if the file name is in that boss's `guides` in `bosses.js`. Add the video there too, as `v`.
- Skilling bosses (Wintertodt, Tempoross and Zalcano) are left out on purpose.
- `group: 1` in `bosses.js` marks group content, which gets 10Boot's line about finding a group on Discord. Guides use `group: true`, and raids always get it. The words are `GROUP` in `src/build.py`.
- A boss counts from 10 kills, or 1 if it has `once`. The page doesn't explain how the bars are worked out, on purpose.

## Home page menu

The "Choose Option" menu on the home page is `OPTIONS` in `src/build.py`. It's one column, like the game's right-click menu, and the colours follow the game's.

## Site switcher

The arrow beside the logo opens a menu of all three sites. It's `src/switcher.py`, and the file is identical in 10boot-website, bootcamp-website and guides-website, so change all three together. The menus only list their own site's pages. `GUIDES_OPEN` greys out Guides on the other two sites when it's `False`.

## Construction tape

The UNDER CONSTRUCTION tape above the header is `src/construction.py`, the same in all three except for `UNDER_CONSTRUCTION`, which turns it on or off for that site. It's only up on the guides site.

## Visit counts and privacy

`src/counter.py` holds the GoatCounter snippet and the tiny Privacy link in the footer. It's identical in 10boot-website, bootcamp-website and guides-website, so change all three together. The privacy page for all three sites is https://10boot.com/privacy/, written in `src/build.py` of 10boot-website. Update it when a site starts collecting, storing or loading something new.

## How guides are written

- Work from 10Boot's own words, such as a video transcript or notes, and keep how they put things. Text that reads like AI isn't wanted.
- `placeholder: true` marks a guide that still has stand-in text. Remove it when the real text is in, or Google will keep skipping the page.
- Plain English for beginner and mid-level players. Explain a term the first time.
- Answer first. Someone who reads only "The short version" should manage.
- Recommend. Give one starter choice and one upgrade, not a list of eight.
- Leave out what doesn't change what the reader does.
- Own words. The OSRS Wiki's text is licensed, so use it for facts and link to it.
- A max hit is just the number, never "up to". A guaranteed hit says "Always".

## Example setups

Gear is always shown with a `loadout` block, so every guide has the same two panels. The gear isn't listed in text: each item's name shows on mouse-over, or on a tap. Look in `guides/tombs-of-amascut.md` for a full one:

    ```loadout
    wearing:
      weapon: [adamantCrossbow, adamant crossbow]
      ammo: [rubyBoltsE5, ruby bolts (e)]
    inventory:
      Melee switch: [[arkanBlade, Arkan blade], [fireCape, fire cape]]
      Potions: [[superRestore4, super restore, 5]]
    ```

- Each item is the icon, the name and, if there's more than one, how many. Names are lower case unless they're a proper name.
- Never tell the reader to leave a slot empty. Say whatever they have is fine and show a good cheap option. The slots: `head`, `cape`, `neck`, `ammo`, `weapon`, `body`, `shield`, `legs`, `hands`, `feet`, `ring`.
- Inventory items are grouped by what they're for, which shows under the name. The groups are fixed: Melee switch, Ranged switch, Magic switch, Special weapons, Tools, Potions, Food, Runes and teleports. Use the ones you need. It holds 28.

Raid guides can be 2,000 words, the others 1,500.

## Mechanic diagrams

Every attack that is dodged by moving gets a diagram, right under its heading. The game is ticks and a grid, so the diagram shows exactly that: a looping GIF with one step per tick, and buttons for full, half and 1/4 speed. The build draws it from a block in the guide, such as this one, cut short from `guides/brutus.md`:

    ```mechanic
    name: snort
    alt: What happens, in a sentence, for people who can't see it.
    grid: [7, 6]
    boss: {icon: beef, size: 3, at: [2, 0]}
    player: [3, 3]
    ticks:
      - {text: He snorts, say: "*snorts*", warn: [[2, 3], [3, 3], [4, 3]]}
      - {text: Step back one tile, player: [3, 4], warn: [[2, 3], [3, 3], [4, 3]]}
      - {text: Puff of smoke, hit: [[2, 3], [3, 3], [4, 3]], smoke: true}
    ```

- Tiles are `[across, down]`, counted from 0 at the top left. A boss's `at` is its top left tile, and `size` is how many tiles wide it is.
- Each line under `ticks` is one game tick, starting at tick 0. `text` is the caption. Give `player` or `boss` a new tile to move them; otherwise they stay put.
- `warn` marks tiles about to be hit, `hit` marks them being hit, `smoke` adds smoke and `say` is the text above the boss.
- `floor: stone` is for fights indoors or underground. Leave it out for grass.
- Attacks that are blocked with a prayer get a diagram too. `pray: magic`, `ranged` or `melee` on a tick turns that prayer on, and adds a sidebar with all three. It stays on until the next `pray`.
- `shoot: {what: lightning, ticks: 2}` sends a projectile from the boss to the player, landing 2 ticks later. `what` is `lightning` or `redjug` (magic), `cheese` or `rock` (ranged). Add `to: [7, 6]` to throw it at a tile instead of the player. Add others in `src/diagram.py`. The build stops if one lands without the right prayer on. A blocked hit shows the game's own 0 hitsplat, `src/icons/hitsplat0.png`. Never draw hitsplats by hand; 10Boot's asset pack has every number.
- `aura: lightning` or `cheese` puts a glow round the boss. That's the cue for the prayer, so put the matching `pray` on the same line, then `shoot` on the next. The 0 hitsplat is the cue to get ready for the next attack.
- `count: false` at the top hides the tick bar, for mechanics where you react to what you see instead of counting.
- Minions: `adds: {icon: brineRatIcon, size: 2, hp: 15}` at the top says what they are. `adds: [[0, 0], [5, 0]]` on a tick places them, in the same order every time, with `~` for a dead one. `kill: [1]` shows the second one (counted from 0) dying to a hitsplat of its Hitpoints, which needs `src/icons/hitsplat<hp>.png`.
- Bosses too big for the grid: `cut: true` in `boss` lets it hang over the edge, so `at` can be negative. `gone: true` on a tick hides it.
- Scenery: `props: {rock: {icon: petRock, size: 1}}` at the top, then `props: {rock: [[4, 4]]}` on a tick. `poison` (green) and `gaps` (missing floor) take tiles. All three stay until changed.
- `glow` marks tiles in yellow for one tick, such as the safe ones. `wave` marks blue tiles that hit, for one tick.
- `shake: true` makes the `hit` tiles jump, for slams. `hands: [left]`, `[right]` or both adds the Warden's hands, on the same side as the tiles they hit.
- `fall: {icon: redSkull, at: [4, 4], from: 0, to: 0.5}` drops something onto a tile, from the top (0) to the floor (1).
- `marks: {red: [1, 1]}` at the top puts coloured squares on the floor (red, black, yellow, white). `lit: red` on a tick lights one up, and `hit` tiles take the colour of the nearest one. `cross: [4, 4]` draws a + where a room is divided, along the edges of that tile.
- Bigger fights: `tile: 28` at the top makes the tiles smaller, so the grid can be up to 15 wide. `slide: [0, 2]` in a prop rolls it 2 tiles down every tick.
- Look up the boss's size, the tiles hit and the number of ticks. Players move one tile a tick walking and two running.
- Preview with `python3 src/build.py --drafts`. It stops if the player is standing on a tile that gets hit.
