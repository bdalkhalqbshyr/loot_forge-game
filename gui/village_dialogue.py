"""In-world conversation, local trade, and commissions presented as one visit."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QDialog, QHBoxLayout, QStackedWidget, QVBoxLayout, QWidget

from gui.art import arch, ellipse, line, polygon
from gui.base_page import quantity
from gui.components import ItemList, button, card, combo, label, row
from gui.theme import GOLD, font
from systems.errors import GameError
from systems.settlement_catalog import BY_SITE


class ResidentPortrait(QWidget):
    """Original illustrated portrait using the resident's 3D costume palette."""

    def __init__(self, person):
        super().__init__()
        self.person = person
        self.setMinimumSize(184, 232)
        self.setAccessibleName(f"Portrait of {person.name}")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        shade = QLinearGradient(0, 0, self.width(), self.height())
        shade.setColorAt(0, QColor("#383344"))
        shade.setColorAt(1, QColor("#272028"))
        p.setBrush(shade)
        p.drawRoundedRect(self.rect(), 9, 9)
        p.translate(self.width() / 2, self.height() / 2)
        scale = min(self.width() / 200, self.height() / 245)
        p.scale(scale, scale)
        arch(p, -80, -100, 160, 193, "#382f3d", "#9f775d", 1.7)
        arch(p, -64, -77, 128, 165, "#423647", "#644c56", .8)
        person = self.person
        polygon(p, [(-59, 78), (-51, 36), (-32, 22), (-20, 21), (-10, 14),
                    (12, 14), (28, 23), (47, 29), (58, 61), (64, 78)], person.coat, "#876351")
        polygon(p, [(-13, 8), (14, 8), (17, 24), (6, 34), (-14, 21)], person.skin, "#a57160")
        polygon(p, [(-25, -32), (-17, -49), (17, -47), (26, -30), (23, 0), (12, 16),
                    (-1, 20), (-16, 12), (-25, -4)], person.skin, "#986657")
        polygon(p, [(-28, -15), (-30, -42), (-25, -56), (-12, -66), (6, -68), (23, -62),
                    (30, -47), (28, -25), (22, -13), (21, -39), (-4, -46), (-19, -37), (-21, -19)],
                person.hair, "#644651")
        ellipse(p, (-14, -27, 5, 5), "#362935")
        ellipse(p, (9, -27, 5, 5), "#362935")
        line(p, [(-15, -30), (-8, -31)], "#594048", 1.7)
        line(p, [(8, -31), (15, -30)], "#594048", 1.7)
        line(p, [(1, -22), (-2, -13), (3, -13)], "#946650", 1.5)
        line(p, [(-7, -1), (0, 1), (7, -1)], "#67414b", 2)
        polygon(p, [(-39, 24), (-22, 21), (-6, 62), (-14, 80), (-28, 53)], "#b68b62", "#d1ad75")
        ellipse(p, (-17, 60, 13, 10), "#6e5148", GOLD)
        if person.key in ("nera", "sable"):
            polygon(p, [(-40, -46), (-23, -60), (16, -62), (38, -48), (33, -41), (-40, -37)],
                    person.coat, "#bc9c84")
        elif person.key == "iona":
            polygon(p, [(-16, 34), (17, 34), (26, 80), (-23, 80)], "#675164", "#ad7e68")
            line(p, [(-16, 44), (18, 44)], GOLD, 1.6)
        p.setBrush(QColor("#28222c"))
        p.setPen(QPen(QColor("#785d58"), 1))
        p.drawRoundedRect(QRectF(-71, 79, 142, 21), 6, 6)
        p.setFont(font(11, True))
        p.setPen(QColor(GOLD))
        p.drawText(QRectF(-71, 78, 142, 22), Qt.AlignmentFlag.AlignCenter, person.role)
        p.end()


class VillagerDialog(QDialog):
    def __init__(self, page, profile):
        super().__init__(page)
        self.page, self.game, self.profile = page, page.game, profile
        self.setWindowTitle(profile.name)
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setMinimumSize(760, 505)
        self.resize(845, 555)
        layout = QVBoxLayout(self)
        title = QHBoxLayout()
        title.addWidget(label(profile.name, "heading"))
        title.addWidget(label(BY_SITE[profile.home][0], "accent"))
        title.addStretch()
        self.purse = label("", "accent")
        title.addWidget(self.purse)
        layout.addLayout(title)

        content = QHBoxLayout()
        content.addWidget(ResidentPortrait(profile), 2)
        self.stages = QStackedWidget()
        self.topic = self._talk()
        self.market = self._market()
        self.journal = self._quests()
        self.tabs = [
            button("Talk", lambda _=False: self.select(0)),
            button("Trade", lambda _=False: self.select(1)),
            button("Commissions", lambda _=False: self.select(2)),
        ]
        layout.addLayout(row(*self.tabs, None))
        for index, tab in enumerate(self.tabs):
            tab.setCheckable(True)
            tab.setProperty("nav", True)
            self.stages.addWidget((self.topic, self.market, self.journal)[index])
        self.tabs[1].setEnabled(bool(self.game.resident_offers(profile.key)))
        self.tabs[2].setEnabled(bool(self.game.resident_quests(profile.key)))
        content.addWidget(self.stages, 6)
        layout.addLayout(content, 1)
        self.notice = label("", "good", True)
        footer = QHBoxLayout()
        footer.addWidget(self.notice, 1)
        footer.addWidget(button("Leave", self.accept))
        layout.addLayout(footer)
        self.select(0)
        self.refresh()

    def _talk(self):
        box, body = card("Conversation")
        self.reply = label(self.profile.greeting, "title", True)
        body.addWidget(self.reply)
        body.addStretch(1)
        for question, answer in self.profile.topics:
            body.addWidget(button(question, lambda _, answer=answer: self.reply.setText(answer)))
        return box

    def _market(self):
        box, body = card("Local trade")
        self.mode = combo((("Buy supplies", "buy"), ("Sell from pack", "sell")))
        self.mode.setAccessibleName("Trade direction")
        body.addWidget(self.mode)
        self.offers = ItemList("Merchant stock")
        body.addWidget(self.offers, 1)
        self.trade_quote = label("", "accent", True)
        body.addWidget(self.trade_quote)
        self.count = quantity("Quantity")
        self.trade_button = button("Buy", self.trade, primary=True)
        body.addLayout(row(label("Quantity", "muted"), self.count, None, self.trade_button))
        self.offers.currentItemChanged.connect(self.select_offer)
        self.count.valueChanged.connect(self._quote)
        self.mode.currentIndexChanged.connect(self.refresh)
        return box

    def _quests(self):
        box, body = card("Commissions")
        self.quests = ItemList("Resident commissions")
        self.quests.setMinimumHeight(86)
        self.quests.setMaximumHeight(129)
        body.addWidget(self.quests)
        self.quest_detail = label("", "muted", True)
        body.addWidget(self.quest_detail)
        body.addStretch(1)
        self.quest_reward = label("", "good", True)
        body.addWidget(self.quest_reward)
        self.pin = button("Pin", self.pin_quest)
        self.pin.setMinimumWidth(75)
        self.accept_quest = button("Accept quest", self.take_quest, primary=True)
        self.claim = button("Claim reward", self.claim_quest, primary=True)
        body.addLayout(row(self.pin, None, self.accept_quest, self.claim))
        self.quests.currentItemChanged.connect(self.select_quest)
        return box

    def select(self, index):
        self.stages.setCurrentIndex(index)
        for i, tab in enumerate(self.tabs):
            tab.setChecked(index == i)

    def refresh(self, *_):
        self.purse.setText(f"{self.game.character.gold:,} gold")
        self.quotes = {}
        rows = []
        buying = self.mode.currentData() == "buy"
        held = {item.item_id: count for item, count in self.game.owned_items()} if not buying else {}
        for item, stock, prices in self.game.resident_offers(self.profile.key):
            available = stock if buying else held.get(item.item_id, 0)
            if not buying and not available:
                continue
            price = prices.buy if buying else prices.sell
            self.quotes[item.item_id] = available, price
            rows.append((item.item_id, f"{item.name}  ·  {price} gold each  ·  {available} available", item, item.description))
        self.offers.populate(rows, "There is nothing to trade in this view.")
        self.select_offer()
        self.by_quest = {quest.quest_id: quest for quest in self.game.resident_quests(self.profile.key)}
        entries = []
        for key, quest in self.by_quest.items():
            status, blockers, _ = self.game.quest_progress(quest)
            state = "Completed" if status == "Completed" else "Locked" if blockers else "Accepted" if status == "InProgress" else "Available"
            entries.append((key, f"{quest.name}  ·  {state}", None, quest.description))
        self.quests.populate(entries, "This resident has no commissions.")
        self.select_quest()
        self.page.window.refresh_header()

    def select_offer(self, *_):
        available, _ = self.quotes.get(self.offers.key, (0, 0))
        self.count.setMaximum(max(1, available))
        self.count.setEnabled(available > 0)
        self.trade_button.setText("Buy" if self.mode.currentData() == "buy" else "Sell")
        self._quote()

    def _quote(self, *_):
        available, price = self.quotes.get(self.offers.key, (0, 0))
        total = self.count.value() * price
        buying = self.mode.currentData() == "buy"
        possible = available > 0 and (not buying or self.game.character.gold >= total)
        self.trade_button.setEnabled(possible)
        self.trade_quote.setText(f"Total · {total} gold" if possible else
                                 "You need more gold for this trade." if available else "Select an available offer.")

    def select_quest(self, *_):
        quest = self.by_quest.get(self.quests.key)
        if quest is None:
            self.quest_detail.clear()
            self.quest_reward.clear()
            for action in (self.pin, self.accept_quest, self.claim):
                action.hide()
            return
        state, blockers, _ = self.game.quest_progress(quest)
        goals = self.game.quest_objectives(quest)
        lines = [quest.description, *[
            f"{'✓' if goal.complete else '○'}  {goal.label}  ·  {goal.count}/{goal.amount}" for goal in goals
        ]]
        if blockers:
            lines.append(" · ".join(blockers))
        elif state == "InProgress" and all(goal.complete for goal in goals):
            lines.append("Ready to claim.")
        self.quest_detail.setText("\n".join(lines))
        reward = [f"{quest.reward_gold} gold", f"{quest.reward_xp} XP"]
        reward.extend(f"{item.quantity} × {item.item.name}" for item in quest.rewards)
        self.quest_reward.setText("Reward · " + " · ".join(reward))
        self.pin.setVisible(state == "InProgress")
        self.pin.setText("Unpin" if self.game.quest_pinned(quest.quest_id) else "Pin")
        self.accept_quest.setVisible(state == "Available")
        self.accept_quest.setEnabled(not blockers)
        self.claim.setVisible(state == "InProgress")
        self.claim.setEnabled(not blockers and all(goal.complete for goal in goals))

    def _act(self, operation, message):
        try:
            outcome = operation()
        except GameError as error:
            self.notice.setText(str(error))
            self.notice.setProperty("role", "error")
        else:
            self.notice.setText(message(outcome) if callable(message) else message)
            self.notice.setProperty("role", "good")
            self.refresh()
        self.notice.style().unpolish(self.notice)
        self.notice.style().polish(self.notice)

    def trade(self):
        item = self.offers.key
        count = self.count.value()
        buy = self.mode.currentData() == "buy"
        self._act(lambda: self.game.resident_trade(self.profile.key, item, count, buy),
                  lambda total: f"{'Paid' if buy else 'Earned'} {total} gold.")

    def take_quest(self):
        quest = self.quests.key
        self._act(lambda: self.game.accept_quest(quest, self.profile.key), "Commission accepted.")

    def claim_quest(self):
        quest = self.quests.key
        self._act(lambda: self.game.complete_quest(quest, self.profile.key),
                  lambda complete: f"Received {complete.reward_gold} gold and {complete.reward_xp} XP.")

    def pin_quest(self):
        quest = self.quests.key
        self._act(lambda: self.game.quest_pin(quest), lambda pinned: "Objective pinned." if pinned else "Objective unpinned.")
