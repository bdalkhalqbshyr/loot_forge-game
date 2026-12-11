# LootForge

LootForge is a desktop RPG inventory and trading simulator for a Data Structures & Algorithms course. Start at the Ashen Forge with a pack, a wooden sword, and 1,000 gold. Trade with the guild, combine ingredients, upgrade your loadout, and work through the quest journal.

## Run

Use Python 3.10 or newer. The application was exercised on Windows with Python 3.14 and PySide6 6.12.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
.venv\Scripts\python -m pytest -q
```

On macOS and Linux, use `.venv/bin/python`. The first launch initializes `lootforge-save.db` from the included SQLite database. Use `python main.py --database path/to/save.db` to open or create another save, or add `--2d` to use the painted previews. The app falls back to the painted views when a 3D scene reports an error.

```powershell
python main.py --smoke
python main.py --screenshots screenshots
python -m data_access.seed custom-save.db
```

The seed command creates a database from `data_access/schema.sql` and `data_access/seed.sql`. It verifies SQLite integrity and foreign keys before installing the file. Pass `--replace` only when you intend to replace that database. Opening a compatible legacy save applies the numbered migrations in a transaction.

## Play

The **Guild Guide** opens on first launch. Reopen it from the sidebar to revisit any of its lessons.

At the **Tavern**, play **Mimic Match** to find six pairs in as few turns as possible. In **Goblin Shift**, click the goblin or press the matching key from 1 to 9. The bearded foreman costs two points. Untimed practice lets you advance each wave by hand, with a separate personal best. Records are kept locally.

- **Inventory** lets you drag stacks to move, merge or swap them. Tab to the grid and use the arrow keys to select and Enter to inspect. Use the filters to find an item by name, type or rarity. Discard asks for confirmation.
- **Equipment** compares compatible gear against the current item before you equip it. Drag the hero to rotate, or use the arrow buttons. The accessory slot and the six armor and weapon slots each accept their designated item kind.
- **Market** includes the fixed-price quartermaster, the guild exchange, and selling from your pack. The exchange fills eligible offers from lowest price upward. The guild reprices its own stock from supply and recent net demand. Player listings keep their asking price.
- **Crafting** shows the selected recipe's direct and transitive ingredients. Scroll to zoom, drag to pan, and use BFS and DFS to highlight the traversal. Raw-material totals combine shared intermediate demand before rounding their batches.
- **Quests** use higher numeric priority first. Easy ranks 15, Medium 10, and Hard 5. Equal priorities retain ascending quest IDs. Complete prerequisites and deliver the listed items to claim a reward. Every level uses 100 × current level XP and carries surplus XP forward.
- **Statistics** charts character totals and pack rarity. **DSA Performance** measures searches and sorts in a worker and runs the 0/1 optimizer. The built-in example reaches value **260** at capacity **20** by taking the sword, shield, and cuirass. The inventory optimizer treats each stack as one candidate.

**Ctrl+S** saves, **Ctrl+Z** undoes, and **Ctrl+Y** redoes. History applies to the running session. Undo restores the inventory, gear, gold, stock, market demand, receipts, and quest progress together. Reduce motion skips counter transitions and traversal animation. Crafting then shows a short still spark effect.

## The Ashwild

Open **Ashwild** from the sidebar or Dashboard to enter the single-player voxel world. Terrain generates in chunks as you travel. Follow the emberstones to Cinderwatch Ruin or use the north map to find Glassroot Grove, the Broken Gate, and the Silent Foundry. Trees, exposed rock and underground veins provide materials for building, trade, and forge recipes.

| Control | Action |
| --- | --- |
| WASD, Space, Shift | Move, jump, and sprint |
| Mouse after clicking the view, or arrow keys | Look around |
| Left click, F, E | Strike or mine, strike only, mine only |
| Right click or B | Place the selected block |
| Keys 1–3 or mouse wheel | Select wood, fieldstone, or packed earth |
| Q, V, R | Hold to guard or tap near impact to parry, dodge, drink a health potion |
| T, G, J | Talk to a nearby resident, light a nearby beacon, open the quest journal |
| Esc, Ctrl+S | Release the mouse, save your expedition |

The creatures signal before they attack. Time Q around the **Parry now** prompt for a counterattack window, or dodge through the strike with V. Land three hits in a row for a staggering finisher. Holding the primary mouse button repeats strikes or mining strokes. Equipment stats affect attack and defense. Discoveries and defeated creatures award XP and gold once. Recall to Ember Camp to rest. A defeat returns you to the camp with full health for up to 20 gold. Mining and building use the same pack as the forge. You can undo those edits until a fight or discovery changes your progress. The saved game includes your location, block edits, and one-time rewards. With `--2d`, the same expedition uses an overhead view and keyboard aiming.

[Ashwild screenshot](screenshots/12-ashwild.png) · [Combat screenshot](screenshots/ashwild-combat.png)

## World map and fast travel

Press **M** in the Ashwild to open the world map. Drag to pan and scroll to zoom. The directory lists residents and all active quests. Quest pins show the next objective with a fixed location or the resident who takes the turn-in. Objectives that can be done anywhere appear in the directory without a pin.

Visit each village on foot to unlock its fast travel destination. Select an unlocked village and choose **Fast travel**. Travel is available outside combat, and your arrival position is written with your next save.

Press **I** from the Ashwild or the map to open the inventory. **Esc** returns to the view you were using.

[Ashwild world map](screenshots/world-map.png)

## Villages and trade

Follow the west road from Ember Camp to **Willowcross**, then take the east road to **Copperwick** and follow the ridge north to **Lanternrest**. Residents walk between their posts as daylight changes. You can rest in any village.

Stand near a resident and press **T**. Ask about the village on the **Talk** tab, compare their prices under **Trade**, or accept and turn in local jobs under **Commissions**. Village prices and stock are independent from the forge market. Stock, receipts, quest progress, and rewards are included in your save.

Start **The Letter at Moonwater** with Mara Reed to meet Fen at the ford. Later jobs lead to Chime Quarry, Galespan Bridge, and Windcall Observatory. The **Villages** journal filter shows local commissions. **Find resident** pins the giver on the world HUD.

[Willowcross](screenshots/village-willowcross.png) · [Village trade](screenshots/village-trade.png) · [Commissions](screenshots/village-commission.png)

## Field quests

The journal contains 24 quests, including ten field objectives and eight village commissions. Start with **Beyond the Ember Gate**. Pin an accepted quest to show its next objective and compass direction in the Ashwild. The four-beacon chain ends at the Silent Foundry, where the Bellkeeper attacks faster after losing half its health. The **Bellkeeper Clasp** is the final quest reward.

Mining, building, crafting, fighting, and lighting beacons count toward their corresponding objectives. You can make progress before accepting a quest. Building commissions count different locations. **Ready to claim** filters the journal to completed objectives. Press **J** to claim a reward from the field.

[Field journal](screenshots/06-quests.png) · [Cinderwatch beacon](screenshots/ashwild-beacon.png)

## Design and complexity

The Qt pages call GameManager. GameManager coordinates the existing domain models, custom structures, and feature systems. Only the repositories open SQLite connections and execute SQL. Saves write one transaction and check a world revision to detect concurrent changes.

| Structure or algorithm | Where it runs | Cost |
| --- | --- | --- |
| CustomArray | Inventory slots and optimizer rows | O(1) indexed access, O(c) occupancy or resize |
| LinkedList | Catalog buckets and graph edges | O(1) prepend, O(n) search or remove |
| Stack | Undo/redo, graph DFS, and BST traversal | O(1) push and pop |
| Queue | Craft requests, BFS, and topological ordering | O(1) enqueue and dequeue |
| HashTable | Catalog, crafting, quest state and market lookups | O(1) expected lookup, O(n) worst case and resize |
| Binary search tree | Exchange offers indexed by price | O(h) key lookup, O(h + k) range query |
| Heap | Ranked quest journal with FIFO tie-breaking | O(log n) insert or extract, O(1) peek |
| Graph | Recipe and quest dependency paths | O(V + E) expected for BFS, DFS, and topological ordering |
| Binary search | Sorted catalog and lookup benchmark | O(log n) after ordering |
| Selection sort | Inventory sorting and benchmark | O(n²) time |
| Merge sort | Ordered catalog and sort benchmark | O(n log n) time, O(n) auxiliary space |
| 0/1 Knapsack | Best-value weighted pack | O(n × capacity) time and space |
| Inventory add/remove | Item stacks in a pack with c slots | O(c) time |
| Undo/redo snapshot | Restore the affected game session | Space scales with saved pack, journal and market data |

BST height h can reach n for sorted insertions. The benchmark excludes index construction for the lookup measurements. Every search receives the same targets and each sort gets the same shuffled input.

## Visual assets

The item icons, QPainter forge mural, tavern artwork, and Qt Quick 3D meshes were made for this project. Rowan’s sculpted mesh drives both the rotatable 3D model and the painted fallback. Run `python -m gui.generate_assets` to regenerate the item PNGs. The interface uses system Georgia and Segoe UI fonts. No third-party art assets are bundled.

[Page captures](screenshots/contact-sheet.png) show the desktop screens. The workspace did not contain SPEC.md. The palette, folder decisions and capacity-20 sample follow the project brief and the choices recorded in [PLAN.md](PLAN.md).
