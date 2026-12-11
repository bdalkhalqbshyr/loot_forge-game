"""The forge dashboard, quest journal, statistics and DSA lab."""

from PySide6.QtCore import QThreadPool, Slot
from PySide6.QtWidgets import QHBoxLayout

from gui.art import ForgeMural
from gui.base_page import Page, quantity
from gui.components import BarChart, ItemList, button, card, combo, label, progress, row
from gui.graph_view import DependencyView
from gui.jobs import Job
from gui.theme import EMBER, GOLD, MINT, RARITY
from gui.trade_pages import dependency_levels


class DashboardPage(Page):
    def __init__(self, window):
        super().__init__(window, "Dashboard", "")
        self.welcome = self.layout.itemAt(1).widget()
        top = QHBoxLayout()
        top.setSpacing(13)
        self.mural = ForgeMural()
        top.addWidget(self.mural, 7)
        quest, focus = card("Guild dispatch")
        self.quest_status = label("", "accent")
        self.quest_title = label("", "title", True)
        self.quest_description = label("", "muted", True)
        self.reward = label("", "good", True)
        focus.addWidget(self.quest_status)
        focus.addWidget(self.quest_title)
        focus.addWidget(self.quest_description)
        focus.addStretch()
        focus.addWidget(self.reward)
        focus.addLayout(row(
            button("Explore Ashwild", lambda: self.window.navigate("Ashwild"), primary=True),
            button("Quest journal", lambda: self.window.navigate("Quests")),
        ))
        top.addWidget(quest, 4)
        self.layout.addLayout(top, 6)
        lower = QHBoxLayout()
        lower.setSpacing(13)
        pack, pack_body = card("Pack")
        self.pack_count = label("", "big")
        self.load = progress()
        self.weight = label("", "muted")
        pack_body.addWidget(self.pack_count)
        pack_body.addWidget(self.load)
        pack_body.addWidget(self.weight)
        pack_body.addStretch()
        pack_body.addWidget(button("Open inventory", lambda: self.window.navigate("Inventory")))
        lower.addWidget(pack, 1)
        gear, gear_body = card("Arsenal")
        self.weapon = label("", "accent", True)
        self.gear_stats = label("", "muted", True)
        gear_body.addWidget(self.weapon)
        gear_body.addWidget(self.gear_stats)
        gear_body.addStretch()
        gear_body.addWidget(button("Review equipment", lambda: self.window.navigate("Equipment")))
        lower.addWidget(gear, 1)
        service, services = card("Workshop")
        self.available = label("", "accent", True)
        services.addWidget(self.available)
        services.addStretch()
        services.addLayout(row(button("Crafting", lambda: self.window.navigate("Crafting")),
                               button("Market", lambda: self.window.navigate("Market"))))
        lower.addWidget(service, 1)
        self.layout.addLayout(lower, 4)

    def refresh(self):
        self.welcome.setText(f"Adventurer {self.game.character.name}  ·  Level {self.game.character.level}")
        quest = next((quest for quest in self.game.quest_journal() if not self.game.quest_progress(quest)[1]), None)
        if quest:
            status, _, _ = self.game.quest_progress(quest)
            self.quest_status.setText(f"{quest.difficulty_name}  ·  {'Active' if status == 'InProgress' else 'Available'}")
            self.quest_title.setText(quest.name)
            self.quest_description.setText(quest.description)
            self.reward.setText(f"+{quest.reward_gold} gold  ·  +{quest.reward_xp} XP")
        else:
            self.quest_status.setText("Quest journal")
            self.quest_title.setText("No dispatches available")
            self.quest_description.setText("Open the journal to review completed quests and prerequisites.")
            self.reward.clear()
        count, capacity, weight = self.game.pack_summary()
        self.pack_count.setText(f"{count} / {capacity} slots")
        self.load.setRange(0, capacity)
        self.load.setValue(count)
        self.weight.setText(f"{weight:g} total weight")
        weapon = self.game.loadout().get("Weapon")
        self.weapon.setText(weapon.name if weapon else "No weapon equipped")
        stats = self.game.stats
        self.gear_stats.setText(f"{stats.total_attack} attack  ·  {stats.total_defense} defense")
        count = sum(not self.game.recipe_missing(recipe.result_item.item_id, 1) for recipe in self.game.recipes())
        self.available.setText(f"{count} recipes with materials on hand")


class QuestsPage(Page):
    def __init__(self, window):
        super().__init__(window, "Quests", "The journal sorts higher priority numbers first. Complete prerequisites to unlock new work.")
        content = QHBoxLayout()
        content.setSpacing(12)
        board, journal = card("Guild journal")
        self.entries = ItemList("Quest journal")
        journal.addWidget(self.entries, 1)
        content.addWidget(board, 4)
        display, info = card()
        self.name = label("", "title", True)
        self.meta = label("", "accent")
        self.description = label("", "muted", True)
        self.objective = label("", "muted", True)
        self.reward = label("", "good", True)
        self.state = label("", "muted", True)
        for widget in (self.name, self.meta, self.description, self.objective, self.reward, self.state):
            info.addWidget(widget)
        self.graph = DependencyView("Quest prerequisites")
        info.addWidget(self.graph, 1)
        self.accept = button("Accept quest", self.accept_quest, primary=True)
        self.claim = button("Claim reward", self.complete_quest, primary=True)
        info.addLayout(row(label("Prerequisite path", "micro"), None, self.accept, self.claim))
        content.addWidget(display, 6)
        self.layout.addLayout(content, 1)
        self.by_id = {}
        self.last_quest = None
        self.entries.currentItemChanged.connect(self.select_quest)

    def refresh(self):
        self.by_id = {quest.quest_id: quest for quest in self.game.quest_journal()}
        entries = []
        for key, quest in self.by_id.items():
            status, blockers, _ = self.game.quest_progress(quest)
            short = ("Completed" if status == "Completed" else "Locked" if blockers
                     else "Active" if status == "InProgress" else "Available")
            entries.append((key, f"{quest.name}   ·   {short}", None, quest.description))
        self.entries.populate(entries, "No quests in the journal.")
        self.select_quest()

    def select_quest(self, *_):
        quest = self.by_id.get(self.entries.key)
        if quest is None:
            self.accept.setEnabled(False)
            self.claim.setEnabled(False)
            return
        state, blockers, missing = self.game.quest_progress(quest)
        finished = state == "Completed"
        self.name.setText(quest.name)
        self.meta.setText(f"{quest.difficulty_name}  ·  Priority {quest.difficulty_priority}  ·  Level {quest.required_level}")
        self.description.setText(quest.description)
        supplies = ", ".join(f"{count} × {item.name}" for item, count in quest.requirements)
        self.objective.setText(f"Deliver {supplies}" if supplies else "No items to deliver.")
        rewards = [f"{quest.reward_gold} gold", f"{quest.reward_xp} XP"]
        rewards.extend(f"{reward.quantity} × {reward.item.name}" for reward in quest.rewards)
        self.reward.setText("Reward · " + "  ·  ".join(rewards))
        if blockers:
            text = "  ·  ".join(blockers)
        elif state == "InProgress":
            text = "Still needed: " + ", ".join(missing) if missing else "Ready to claim."
        else:
            text = "Available to accept."
        self.state.setText(text)
        self.accept.setVisible(not finished and state != "InProgress")
        self.accept.setEnabled(not blockers)
        self.claim.setVisible(not finished and state == "InProgress")
        self.claim.setEnabled(not blockers and not missing)
        if self.last_quest != quest.quest_id:
            self.last_quest = quest.quest_id
            prerequisites, links = self.game.quest_dependencies(quest)
            self.graph.configure(
                ((node.quest_id, node.name, None, node.description) for node in prerequisites),
                links, dependency_levels(quest.quest_id, links),
            )

    def accept_quest(self):
        self.act(lambda: self.game.accept_quest(self.entries.key), "Quest accepted.")

    def complete_quest(self):
        self.act(lambda: self.game.complete_quest(self.entries.key),
                 lambda quest: f"Claimed {quest.reward_gold} gold and {quest.reward_xp} XP.")


class StatisticsPage(Page):
    def __init__(self, window):
        super().__init__(window, "Statistics", "Health, gear bonuses, pack composition and trading totals.")
        top = QHBoxLayout()
        top.setSpacing(12)
        sheet, sheet_body = card("Character totals")
        self.vitals = label("", "accent", True)
        sheet_body.addWidget(self.vitals)
        self.vital_chart = BarChart()
        sheet_body.addWidget(self.vital_chart, 1)
        top.addWidget(sheet, 1)
        collection, collection_body = card("Inventory rarity")
        self.collection_chart = BarChart("Your pack is empty")
        collection_body.addWidget(self.collection_chart, 1)
        top.addWidget(collection, 1)
        self.layout.addLayout(top, 6)
        lower = QHBoxLayout()
        lower.setSpacing(12)
        trades, trade_body = card("Trading totals")
        self.balance = label("", "big")
        self.trade = label("", "muted", True)
        trade_body.addWidget(self.balance)
        trade_body.addWidget(self.trade)
        trade_body.addStretch()
        lower.addWidget(trades, 1)
        activity, activity_body = card("Recent actions")
        self.actions = label("", "muted", True)
        activity_body.addWidget(self.actions)
        activity_body.addStretch()
        lower.addWidget(activity, 1)
        self.layout.addLayout(lower, 4)

    def refresh(self):
        hero, stats = self.game.character, self.game.stats
        self.vitals.setText(f"{hero.name}  ·  {hero.current_health}/{stats.total_health} HP  ·  {stats.speed:g} speed  ·  {stats.critical_chance:g}% critical")
        self.vital_chart.set_rows((("Max health", stats.total_health, EMBER, ""), ("Attack", stats.total_attack, GOLD, ""),
                                   ("Defense", stats.total_defense, MINT, ""), ("Speed", stats.speed, "#b49fd4", ""),
                                   ("Critical chance", stats.critical_chance, "#9fbbd0", "%")))
        items = self.game.pack()
        collection = tuple((rarity, sum(entry.quantity for entry in items if entry.item.rarity == rarity), color, "")
                           for rarity, color in RARITY.items())
        self.collection_chart.set_rows(collection if items else ())
        bought, sold = self.game.trade_totals()
        self.balance.setText(f"{hero.gold:,} gold")
        self.trade.setText(f"{bought:,} gold spent  ·  {sold:,} gold earned from sales")
        self.actions.setText("\n".join(self.game.recent_actions()) or "Actions appear here as you play.")


class PerformancePage(Page):
    def __init__(self, window):
        super().__init__(window, "DSA Performance", "Run timed searches and sorts, or solve a 0/1 packing problem.")
        content = QHBoxLayout()
        content.setSpacing(12)
        benchmark_panel, timing = card("Search & sort benchmark")
        self.workload = combo((("200 records", 200), ("1,000 records", 1000), ("2,500 records", 2500)))
        self.workload.setCurrentIndex(1)
        self.workload.setAccessibleName("Benchmark record count")
        self.run = button("Run benchmark", self.run_benchmark, primary=True)
        timing.addLayout(row(self.workload, None, self.run))
        self.chart = BarChart("Run the benchmark to measure each algorithm.")
        timing.addWidget(self.chart, 1)
        self.benchmark_status = label("All lookups use the same 300 targets. Sorts start from the same shuffled input.", "muted", True)
        timing.addWidget(self.benchmark_status)
        content.addWidget(benchmark_panel, 6)
        solver, form = card("0/1 Knapsack")
        self.source = combo((("Capacity-20 example", True), ("Current inventory", False)))
        self.source.setAccessibleName("Optimizer item source")
        self.capacity = quantity("Weight limit", 500)
        self.capacity.setMinimum(0)
        self.capacity.setValue(20)
        form.addLayout(row(self.source, label("Limit", "muted"), self.capacity))
        self.summary = label("", "big", True)
        form.addWidget(self.summary)
        self.items = ItemList("Selected knapsack entries")
        form.addWidget(self.items, 1)
        form.addWidget(label("Each candidate can be selected once. An inventory stack counts as one candidate.", "muted", True))
        form.addWidget(button("Optimize", self.solve, primary=True))
        self.source.currentIndexChanged.connect(self.solve)
        content.addWidget(solver, 5)
        self.layout.addLayout(content, 1)
        self.jobs = QThreadPool(self)
        self.job = None

    def refresh(self):
        self.solve()

    def solve(self, *_):
        result = self.game.optimize_pack(self.capacity.value(), self.source.currentData())
        self.summary.setText(f"{result.value:,} value  ·  {result.weight} wt")
        self.items.populate(((index, f"{item.name}  ·  {item.weight} wt  ·  {item.value} gold", None, "")
                             for index, item in enumerate(result.selected)), "Nothing fits within this weight limit.")

    def run_benchmark(self):
        self.run.setEnabled(False)
        self.workload.setEnabled(False)
        self.benchmark_status.setText("Benchmark running…")
        size = self.workload.currentData()
        self.job = Job(lambda: self.game.performance_benchmark(size))
        self.job.signals.complete.connect(self.show_benchmark)
        self.job.signals.failed.connect(self.benchmark_error)
        self.jobs.start(self.job)

    @Slot(object)
    def show_benchmark(self, results):
        self.chart.set_rows((name, value, (EMBER, GOLD, MINT)[index % 3], " ms")
                            for index, (name, value) in enumerate(results))
        self.benchmark_status.setText("Elapsed milliseconds. Index construction is excluded from lookup timings.")
        self.run.setEnabled(True)
        self.workload.setEnabled(True)

    @Slot(str)
    def benchmark_error(self, message):
        self.benchmark_status.setText(f"Benchmark failed. {message}")
        self.run.setEnabled(True)
        self.workload.setEnabled(True)
