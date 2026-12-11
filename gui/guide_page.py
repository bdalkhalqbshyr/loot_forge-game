"""First-launch and on-demand lessons for the forge."""

from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QStackedWidget, QVBoxLayout

from gui.art import ROOT
from gui.base_page import Page
from gui.components import button, card, label, progress, row
from gui.scene import SceneFallback


@dataclass(frozen=True)
class Lesson:
    title: str
    lead: str
    steps: tuple
    icon: str
    page: str
    action: str


LESSONS = (
    Lesson("Welcome to LootForge", "The guild has stocked your pack for your first day at the Ashen Forge.", (
        "The sidebar takes you to your inventory, equipment, market, forge, quests, tavern, and statistics.",
        "Start on the Dashboard to see your gold, gear, and the guild’s current dispatch.",
    ), "ingot", "Inventory", "Explore your pack"),
    Lesson("Pack and equipment", "Your starter pack includes leather armor and a wooden shield. Try putting them on.", (
        "Drag between inventory slots to move, swap, or merge stacks. Hover for details.",
        "Select your shield and press Equip. Open Equipment to compare compatible gear or drag the hero to turn it.",
    ), "shield", "Inventory", "Open inventory"),
    Lesson("Buy and sell", "The quartermaster has fixed prices. The guild exchange raises and lowers its quotes with demand.", (
        "Select a shop item, set the quantity, and press Buy. The pack and your gold update together.",
        "Use Sell from pack to sell unwanted items or list an offer at your own price.",
    ), "ring", "Market", "Open market"),
    Lesson("Make something", "The Iron Ingot recipe is ready with the materials in a fresh pack.", (
        "Open Crafting, choose Iron Ingot, and press Craft. One batch uses two iron ore and one coal.",
        "Scroll to zoom the recipe graph. BFS and DFS reveal which ingredients lead to a product.",
    ), "ore", "Crafting", "Open the forge"),
    Lesson("Take on a quest", "First Hunt is the quickest way to earn XP and reach level two.", (
        "Accept First Hunt and bring two iron ore to the guild. Open Quests to claim the reward.",
        "Locked quests show their required level and prerequisite quests.",
    ), "potion", "Quests", "Open quests"),
    Lesson("Explore the Ashwild", "Learn to build and defend yourself beyond the guild’s ember gate.", (
        "Use WASD to move, Space to jump, and Shift to sprint. Click to look with the mouse or aim with the arrow keys.",
        "Aim at blocks to mine or build. Time Q to parry a strike, press V to dodge, and chain three hits for a finisher.",
        "Press T to talk to a villager. M opens the world map, with fast travel to discovered villages. I opens your inventory.",
    ), "sword", "Ashwild", "Enter the Ashwild"),
    Lesson("Rest, play, and save", "Take a seat at The Soot & Spoon. The mimic and the goblins are waiting.", (
        "Play Mimic Match for pairs or Goblin Shift for a quick reflex challenge. Your personal bests are saved locally.",
        "Ctrl+S saves. Ctrl+Z undoes and Ctrl+Y redoes. Open Guild Guide in the sidebar whenever you need these lessons.",
    ), "food", "Tavern", "Open the tavern"),
)


class GuidePage(Page):
    def __init__(self, window):
        super().__init__(window, "Guild Guide", "Learn the forge at your pace. You can return to any lesson from the sidebar.")
        self.index = 0
        content = QHBoxLayout()
        content.setSpacing(12)
        topics, topic_list = card("Lessons")
        topics.setMinimumWidth(222)
        self.topics = []
        for index, lesson in enumerate(LESSONS):
            control = button(lesson.title, lambda _, index=index: self.select(index))
            control.setProperty("nav", True)
            control.setCheckable(True)
            topic_list.addWidget(control)
            self.topics.append(control)
        topic_list.addStretch()
        topic_list.addWidget(button("Back to dashboard", lambda: self.window.navigate("Dashboard")))
        content.addWidget(topics, 2)
        panel, body = card()
        self.counter = label("", "accent")
        body.addWidget(self.counter)
        self.track = progress()
        body.addWidget(self.track)
        self.lessons = QStackedWidget()
        for index, lesson in enumerate(LESSONS):
            display, lesson_body = card()
            lesson_body.setContentsMargins(23, 18, 23, 16)
            details = QVBoxLayout()
            details.setSpacing(10)
            icon = QLabel()
            sprite = QPixmap(str(ROOT / "gui/assets/items" / f"{lesson.icon}.png"))
            icon.setPixmap(sprite.scaled(84, 84, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            title = label(lesson.title, "heading", True)
            details.addLayout(row(icon, title, None, gap=14))
            details.addWidget(label(lesson.lead, "accent", True))
            for step in lesson.steps:
                instruction = label("•  " + step, "muted", True)
                instruction.setContentsMargins(0, 7, 0, 7)
                details.addWidget(instruction)
            details.addStretch()
            details.addLayout(row(button(lesson.action, lambda _, page=lesson.page: self.window.navigate(page)), None))
            if index == 0:
                welcome = QHBoxLayout()
                welcome.addLayout(details, 5)
                self.portrait = SceneFallback("hero")
                self.portrait.setMinimumWidth(226)
                welcome.addWidget(self.portrait, 4)
                lesson_body.addLayout(welcome)
            else:
                lesson_body.addLayout(details)
            self.lessons.addWidget(display)
        body.addWidget(self.lessons, 1)
        self.previous = button("Previous lesson", lambda: self.select(self.index - 1))
        self.next = button("Next lesson", self.advance, primary=True)
        body.addLayout(row(self.previous, None, self.next))
        content.addWidget(panel, 7)
        self.layout.addLayout(content, 1)
        self.select(0)

    def select(self, index):
        if not 0 <= index < len(LESSONS):
            return
        self.index = index
        self.lessons.setCurrentIndex(index)
        self.counter.setText(f"Lesson {index + 1} of {len(LESSONS)}")
        self.track.setRange(0, len(LESSONS))
        self.track.setValue(index + 1)
        for position, control in enumerate(self.topics):
            control.setChecked(position == index)
        self.previous.setEnabled(index > 0)
        self.next.setText("Finish guide" if index == len(LESSONS) - 1 else "Next lesson")

    def advance(self):
        if self.index == len(LESSONS) - 1:
            self.window.navigate("Dashboard")
            self.window.feedback("You’re ready. The Ashen Forge is yours to explore.")
        else:
            self.select(self.index + 1)

    def refresh(self):
        self.portrait.gear = self.game.loadout()
        self.portrait.update()
        self.select(self.index)
