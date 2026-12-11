# LootForge implementation plan

The workspace and original RPG_Project.rar do not include SPEC.md. This plan uses the requirements in the project request. The exact SPEC directory layout, palette and knapsack input remain unverified. The project owner asked us to choose and apply a suitable design. The implementation uses a charcoal-and-ember palette, a single systems package, and a documented 20-capacity example with an optimum of 260.

## Baseline and verified gaps

- All 68 existing tests pass. They cover InventorySystem, ItemManager, HashTable, LinkedList and hash versus linear lookup.
- `system/` and `business/` both exist. There is no existing `systems/`. Root crafting imports a graph module at a path that does not exist. The Member 6 module has two BST implementations, duplicate market models, executable demos and an import targeting the missing package.
- Inventory already exposes `get_item_quantity(item_id)`, `remove_item_by_id(item_id, quantity)`, `remove_item(slot_index, quantity)` and `add_item(Item, quantity) -> bool`. Crafting instead calls `get_quantity` and passes IDs to both add and slot removal. Crafting ignores Boolean failures and its exception rollback cannot restore original slots. Market uses similar incompatible calls, and can charge gold and decrement listing stock before checking the buyer's inventory.
- The second Inventory in core uses a Python list. Quest and Recipe definitions also appear in both core and systems. Empty duplicate stack, heap, undo, transaction, service and repository modules add ambiguity.
- The graph implements BFS and DFS with built-in containers and leaves obsolete dependencies on recipe replacement. The original crafting queue uses a Python list. Undo history transfers records between stacks without changing game state. Quest completion ignores item rewards, player level and prerequisites. Existing data and a max-heap agree on larger numeric priorities first (Easy 15, Medium 10, Hard 5).
- SQLite integrity and foreign-key checks pass. Armor slots share the same allowed type and the database does not enforce exact item-slot compatibility. Duplicate names are Iron Sword (101/1014), Iron Helmet (102/1017) and Health Potion (103/1022). No accessory slot, item description or image path, current health, speed, critical chance, quest objectives or quest dependencies exist. QuestRewards exists and is empty. The existing schema prevents multiple purchase records for a partially filled market listing. Market listing item and seller references are unenforced.
- Both main.py and the GUI are absent, so the initial workspace cannot launch an app. The supplied workspace also has no Git metadata. Initialize Git and commit the supplied baseline with this plan before changing code.

## Target structure

- `main.py` starts the desktop app. `gui/` contains widgets, QML and original visual assets.
- `systems/` contains GameManager and gameplay services. `core/` contains the existing domain models.
- `data_structures/` contains CustomArray, LinkedList, Stack, Queue, HashTable, BST, Heap and Graph. Algorithm demos exercise the same implementations used for inventory sorting, market ordering and recipe traversal.
- `data_access/` contains connection and repositories, schema, migration, seed and the SQLite database. SQL stays inside this layer.
- `tests/` retains the baseline assertions with updated import paths and adds unit and integration coverage.

## Phases

1. Move and consolidate modules, retain tested implementations, standardize inventory calls, and protect crafting and market operations from partial failure. Run pytest and a command-line integration smoke.
2. Connect GameManager, repositories and transactional save/load. Complete character progression, equipment, trade, quests, recipe exploration, undo/redo, algorithms and the knapsack example. Run tests and the GameManager smoke.
3. Safely upgrade the supplied database and verify a fresh repeatable seed. Add exact slot validation, item metadata, character stats, accessory gear and quest content. Verify database constraints, run tests and load both the upgraded and freshly seeded databases.
4. Build the eight dark-forge pages, QPainter and QGraphicsView interactions, Qt Quick 3D scenes with a fallback, keyboard shortcuts, feedback and reduced motion. Launch at 1280×720 and capture and inspect all pages. Document usage, algorithm complexity, assets, verification and remaining gaps.

Run tests and start the entry point available at each boundary. Commit and report each phase separately.

## Phase verification

| Phase | Checks |
| --- | --- |
| Integration | 75 tests and a headless crafting smoke |
| Gameplay | 83 tests and a transactional buy, equip, save and reload smoke |
| Database | 87 tests, fresh seed reproducibility, exact slot constraints and original database migration |
| Desktop | 91 tests, eight 1280×720 page captures, the item inspection capture, and native 3D and 2D fallback checks |
