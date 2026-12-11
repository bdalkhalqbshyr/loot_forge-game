"""Shop, exchange and crafting screens."""

from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QMessageBox

from gui.base_page import Detail, Page, quantity
from gui.components import ItemList, button, card, combo, label, row
from gui.graph_view import DependencyView
from gui.scene import SceneView
from systems.errors import GameError


class MarketPage(Page):
    def __init__(self, window):
        super().__init__(window, "Market", "Trade at fixed shop prices or match offers on the guild exchange.")
        content = QHBoxLayout()
        listing, stock = card("Trading board")
        self.mode = combo((("Quartermaster", "shop"), ("Guild exchange", "exchange"), ("Sell from pack", "sell")))
        self.mode.setAccessibleName("Market view")
        self.filter = QLineEdit()
        self.filter.setPlaceholderText("Filter items by name")
        self.filter.setAccessibleName("Market item search")
        stock.addLayout(row(self.mode, self.filter))
        self.rows = ItemList("Trade offers")
        stock.addWidget(self.rows, 1)
        self.board_note = label("", "micro", True)
        stock.addWidget(self.board_note)
        content.addWidget(listing, 6)
        self.details = Detail("Trade")
        self.details.setMinimumWidth(315)
        self.quote = label("", "big", True)
        self.details.body.addWidget(self.quote)
        self.note = label("", "muted", True)
        self.details.body.addWidget(self.note)
        self.count = quantity("Trade quantity")
        self.details.body.addLayout(row(label("Quantity", "muted"), self.count, None))
        self.price = quantity("Asking price per item", 999999)
        self.price.setFixedWidth(135)
        self.ask = label("Asking price", "muted")
        self.details.body.addLayout(row(self.ask, self.price, None))
        self.primary = button("Buy", self.primary_trade, primary=True)
        self.sell_guild = button("Sell to guild", self.sell_to_guild)
        self.secondary = button("List offer", self.secondary_trade)
        self.inspect_button = button("Inspect", self.inspect_trade)
        self.details.body.addStretch()
        self.details.body.addLayout(row(self.primary, self.inspect_button))
        self.details.body.addLayout(row(self.sell_guild, self.secondary))
        content.addWidget(self.details, 4)
        self.layout.addLayout(content, 1)
        self.mode.currentIndexChanged.connect(self.refresh)
        self.filter.textChanged.connect(self.refresh)
        self.rows.currentItemChanged.connect(self.select_trade)
        self.count.valueChanged.connect(self.update_quote)
        self.data = {}

    def refresh(self):
        mode = self.mode.currentData()
        if mode == "shop":
            entries = ((offer.item.item_id, offer.item, offer.quantity, offer.item.price, False)
                       for offer in self.game.shop_offers())
            self.board_note.setText("Quartermaster prices are fixed. Gold and shop stock update together.")
        elif mode == "exchange":
            entries = ((offer.listing_id, offer.item, offer.quantity, offer.price_per_unit,
                        offer.seller_character_id == self.game.character.character_id)
                       for offer in self.game.exchange_offers())
            self.board_note.setText("Guild offers reprice as supply and demand change. Your listings keep their asking price.")
        else:
            entries = ((item.item_id, item, count, self.game.exchange_quote(item), False)
                       for item, count in self.game.owned_items())
            self.board_note.setText("Sell directly to the shop or guild, or reserve stock in your own exchange offer.")
        needle = self.filter.text().casefold().strip()
        self.data = {key: (item, count, price, own) for key, item, count, price, own in entries
                     if needle in item.name.casefold()}
        rows = ((key, f"{item.name}      {'Your offer' if own else str(price) + ' gold'}   ·   ×{count}",
                 item, self.item_tooltip(item)) for key, (item, count, price, own) in self.data.items())
        self.rows.populate(rows, "No items match this view.")
        self.select_trade()

    def select_trade(self, *_):
        mode = self.mode.currentData()
        entry = self.data.get(self.rows.key)
        is_sell = mode == "sell"
        self.price.setVisible(is_sell)
        self.ask.setVisible(is_sell)
        self.secondary.setVisible(is_sell)
        self.sell_guild.setVisible(is_sell)
        if entry is None:
            self.details.show_item(self.game, None, empty="Select an offer or an item from your pack.")
            for control in (self.primary, self.secondary, self.sell_guild, self.inspect_button, self.count, self.price):
                control.setEnabled(False)
            self.quote.clear()
            self.note.clear()
            return
        item, count, price, own = entry
        self.details.show_item(self.game, item, count)
        self.primary.setText("Sell to shop" if is_sell else "Withdraw" if own else "Buy")
        self.secondary.setText("List offer")
        self.own = own
        self.inspect_button.setEnabled(True)
        self.count.setMaximum(max(1, count))
        self.count.setEnabled(not own and count > 0)
        self.price.setEnabled(is_sell)
        self.price.setValue(max(1, price))
        self.secondary.setEnabled(is_sell)
        self.sell_guild.setEnabled(is_sell)
        self.update_quote()

    def update_quote(self, *_):
        entry = self.data.get(self.rows.key)
        if entry is None:
            return
        item, count, price, own = entry
        amount = self.count.value()
        mode = self.mode.currentData()
        if mode == "sell":
            shop = self.game.shop_sale_quote(item)
            broker = self.game.exchange_sale_quote(item)
            self.quote.setText(f"{shop * amount} gold")
            self.note.setText(f"Guild offer {broker * amount} gold for {amount}." if amount else "")
            self.primary.setEnabled(True)
            return
        self.quote.setText(f"{price * amount} gold" if not own else f"{price} gold per item")
        if own:
            self.note.setText("Withdrawing returns this offer's remaining items to your pack.")
        elif count == 0:
            self.note.setText("Out of stock at the quartermaster.")
        elif mode == "exchange":
            self.note.setText("This is your maximum total. Cheaper eligible offers fill first.")
        else:
            self.note.setText(f"{price} gold per item")
        allowed = own or (count > 0 and (mode == "exchange" or price * amount <= self.game.character.gold))
        self.primary.setEnabled(allowed)
        if not allowed and count > 0:
            self.note.setText("You need more gold for this purchase.")

    def primary_trade(self):
        key = self.rows.key
        entry = self.data.get(key)
        if entry is None:
            return
        item, _, price, own = entry
        amount = self.count.value()
        mode = self.mode.currentData()
        if mode == "shop":
            self.act(lambda: self.game.buy_shop(item.item_id, amount), lambda cost: f"Purchased for {cost} gold.")
        elif mode == "sell":
            self.act(lambda: self.game.sell_shop(item.item_id, amount), lambda total: f"Sold for {total} gold.")
        elif own:
            answer = QMessageBox.question(self, "Withdraw offer", f"Withdraw your offer for {item.name}?")
            if answer == QMessageBox.StandardButton.Yes:
                self.act(lambda: self.game.market_cancel(key), "Offer withdrawn.")
        else:
            self.act(lambda: self.game.market_buy_offer(item.item_id, amount, price),
                     lambda cost: f"Exchange filled for {cost} gold.")

    def sell_to_guild(self):
        entry = self.data.get(self.rows.key)
        if entry:
            self.act(lambda: self.game.market_sell(entry[0].item_id, self.count.value()),
                     lambda total: f"Sold to the guild for {total} gold.")

    def secondary_trade(self):
        entry = self.data.get(self.rows.key)
        if entry is None:
            return
        item = entry[0]
        self.act(lambda: self.game.market_list(item.item_id, self.count.value(), self.price.value()),
                 "Offer listed on the exchange.")

    def inspect_trade(self):
        entry = self.data.get(self.rows.key)
        if entry:
            self.inspect(entry[0])


class CraftingPage(Page):
    def __init__(self, window):
        super().__init__(window, "Crafting", "Follow a recipe's ingredients back to their raw materials.")
        content = QHBoxLayout()
        content.setSpacing(12)
        codex, books = card("Recipe book")
        self.recipes = ItemList("Forge recipes")
        books.addWidget(self.recipes, 1)
        self.raw = label("", "muted", True)
        books.addWidget(self.raw)
        content.addWidget(codex, 3)
        dependency, board = card()
        self.title = label("Dependencies", "title")
        board.addLayout(row(self.title, None,
                            button("BFS", lambda: self.traverse("bfs"), tip="Breadth-first search"),
                            button("DFS", lambda: self.traverse("dfs"), tip="Depth-first search"),
                            button("Fit", lambda: self.graph.fit(), tip="Fit all nodes to the view")))
        self.graph = DependencyView("Recipe dependency graph")
        board.addWidget(self.graph, 5)
        self.path = label("", "micro", True)
        board.addWidget(self.path)
        bottom = QHBoxLayout()
        self.forge = SceneView("forge", window.force_fallback)
        bottom.addWidget(self.forge, 3)
        controls, form = card("Forge batch")
        self.requirements = label("", "muted", True)
        self.requirements.setMinimumHeight(31)
        self.count = quantity("Crafting batches", 20)
        self.craft_button = button("Craft", self.craft, primary=True)
        form.addWidget(self.requirements)
        form.addLayout(row(label("Batches", "muted"), self.count, None, self.craft_button))
        bottom.addWidget(controls, 5)
        board.addLayout(bottom, 4)
        content.addWidget(dependency, 7)
        self.layout.addLayout(content, 1)
        self.last_recipe = None
        self.recipes.currentItemChanged.connect(self.select_recipe)
        self.count.valueChanged.connect(self.update_materials)

    def refresh(self):
        orders = []
        for recipe in self.game.recipes():
            item = recipe.result_item
            ready = not self.game.recipe_missing(item.item_id, 1)
            name = f"{item.name}  ✓" if ready else item.name
            tip = self.item_tooltip(item) + ("<br>Materials available" if ready else "<br>Materials needed")
            orders.append((item.item_id, name, item, tip))
        self.recipes.populate(orders, "No known recipes.")
        self.select_recipe()

    def select_recipe(self, *_):
        key = self.recipes.key
        recipe = self.game.recipe(key) if key is not None else None
        if recipe is None:
            self.craft_button.setEnabled(False)
            return
        if key != self.last_recipe:
            self.last_recipe = key
            self.title.setText(recipe.result_item.name)
            self.path.setText("Scroll to zoom · Drag to pan")
            materials = self.game.recipe_raw_materials(key)
            self.raw.setText("Raw materials for one output\n" + ", ".join(
                f"{count} × {item.name}" for item, count in materials
            ))
            nodes = self.game.recipe_dependencies(key)
            links = self.game.recipe_edges(key)
            self.graph.configure(
                ((item.item_id, item.name, item, self.item_tooltip(item)) for item in nodes),
                links, dependency_levels(key, links),
            )
        self.update_materials()

    def update_materials(self, *_):
        key = self.recipes.key
        recipe = self.game.recipe(key) if key is not None else None
        if recipe is None:
            return
        times = self.count.value()
        try:
            output = self.game.recipe_preview(key, times)
        except GameError as error:
            self.requirements.setText(str(error))
            self.craft_button.setEnabled(False)
            return
        inputs = " · ".join(f"{part.required_quantity * times} × {part.required_material.name}"
                            for part in recipe.materials)
        self.requirements.setText(f"{inputs}\nProduces {output} × {recipe.result_item.name}")
        self.craft_button.setEnabled(True)

    def traverse(self, method):
        key = self.recipes.key
        if key is None:
            return
        order = self.game.recipe_dependencies(key, method)
        self.path.setText(f"{method.upper()}   " + " → ".join(item.name for item in order))
        self.graph.animate((item.item_id for item in order), self.window.reduced_motion)

    def craft(self):
        key = self.recipes.key
        outcome = self.act(lambda: self.game.craft(key, self.count.value()),
                           lambda count: f"Forged {count} × {self.game.item(key).name}.")
        if outcome:
            self.forge.spark(self.window.reduced_motion)


def dependency_levels(root, edges):
    """Place inputs from right to left, keeping shared materials in one lane."""
    levels = {root: 0}
    pending = [root]
    while pending:
        key = pending.pop()
        for source, target, _ in edges:
            if target == key and levels.get(source, -1) < levels[key] + 1:
                levels[source] = levels[key] + 1
                pending.append(source)
    return levels
