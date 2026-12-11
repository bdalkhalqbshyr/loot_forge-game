"""
systems/crafting_system.py
Member 7 - Crafting System

الوظائف:
  1. تصميم Recipes
  2. التحقق من توفر المواد
  3. خصم المواد المستخدمة
  4. إنتاج العنصر الجديد
  5. Recipe Dependency Explorer

الـ Inventory لازم يوفر 3 دوال (اتفق عليهم مع Member بتاع الـ Inventory):
    inventory.get_quantity(item_id) -> int
    inventory.remove_item(item_id, qty)
    inventory.add_item(item_id, qty)
"""

from data_structures.graph import Graph


class Recipe:
    def __init__(self, result_id, ingredients, result_qty=1):
        """ingredients: {item_id: quantity}"""
        self.result_id = result_id
        self.ingredients = dict(ingredients)
        self.result_qty = result_qty

    def __repr__(self):
        return f"Recipe({self.result_id} x{self.result_qty} <- {self.ingredients})"


class CraftResult:
    def __init__(self, success, message, item_id=None, qty=0):
        self.success = success
        self.message = message
        self.item_id = item_id
        self.qty = qty

    def __repr__(self):
        return f"CraftResult({self.success}, '{self.message}')"


class CraftingSystem:
    def __init__(self):
        self.recipes = {}            # Hash Table: result_id -> Recipe
        self.graph = Graph()         # ingredient -> product (weight = qty)
        self.craft_queue = []        # Queue (FIFO) لعمليات الـ Crafting
        self._q_head = 0

    # ------------------------------------------------------------
    # 1) Recipes
    # ------------------------------------------------------------
    def add_recipe(self, result_id, ingredients, result_qty=1):
        if not ingredients:
            raise ValueError("Recipe must have at least one ingredient")
        if result_id in ingredients:
            raise ValueError("Item can't be an ingredient of itself")

        recipe = Recipe(result_id, ingredients, result_qty)
        old = self.recipes.get(result_id)
        self._apply_recipe_to_graph(recipe)

        # منع الـ Cycles (A محتاج B و B محتاج A)
        if self.graph.has_cycle():
            self._remove_recipe_from_graph(recipe)
            if old:
                self._apply_recipe_to_graph(old)
            raise ValueError(f"Recipe for '{result_id}' creates a circular dependency")

        self.recipes[result_id] = recipe
        return recipe

    def _apply_recipe_to_graph(self, recipe):
        self.graph.add_vertex(recipe.result_id)
        for ing, qty in recipe.ingredients.items():
            self.graph.add_edge(ing, recipe.result_id, qty)

    def _remove_recipe_from_graph(self, recipe):
        for ing in recipe.ingredients:
            self.graph.remove_edge(ing, recipe.result_id)

    def get_recipe(self, item_id):
        return self.recipes.get(item_id)

    def is_craftable(self, item_id):
        return item_id in self.recipes

    def is_raw_material(self, item_id):
        return item_id not in self.recipes

    # ------------------------------------------------------------
    # 2) التحقق من توفر المواد
    # ------------------------------------------------------------
    def missing_materials(self, item_id, inventory, times=1):
        """بترجع {item_id: الكمية الناقصة}. لو فاضية يبقى المواد كاملة."""
        recipe = self._require_recipe(item_id)
        missing = {}
        for ing, qty in recipe.ingredients.items():
            need = qty * times
            have = inventory.get_quantity(ing)
            if have < need:
                missing[ing] = need - have
        return missing

    def can_craft(self, item_id, inventory, times=1):
        return len(self.missing_materials(item_id, inventory, times)) == 0

    # ------------------------------------------------------------
    # 3 + 4) خصم المواد + إنتاج العنصر
    # ------------------------------------------------------------
    def craft(self, item_id, inventory, times=1):
        if item_id not in self.recipes:
            return CraftResult(False, f"No recipe for '{item_id}'")
        if times < 1:
            return CraftResult(False, "times must be >= 1")

        missing = self.missing_materials(item_id, inventory, times)
        if missing:
            return CraftResult(False, f"Missing materials: {missing}")

        recipe = self.recipes[item_id]
        # الخصم بعد التأكد من كل المواد (يعني مفيش خصم نصف نصف)
        for ing, qty in recipe.ingredients.items():
            inventory.remove_item(ing, qty * times)

        produced = recipe.result_qty * times
        try:
            inventory.add_item(item_id, produced)
        except Exception as e:
            # Inventory ممتلئ مثلاً -> رجّع الخامات
            for ing, qty in recipe.ingredients.items():
                inventory.add_item(ing, qty * times)
            return CraftResult(False, f"Could not add crafted item: {e}")

        return CraftResult(True, f"Crafted {produced} x {item_id}", item_id, produced)

    # ------------------------------------------------------------
    # Queue: تنظيم عمليات الـ Crafting
    # ------------------------------------------------------------
    def enqueue_craft(self, item_id, times=1):
        self._require_recipe(item_id)
        self.craft_queue.append((item_id, times))

    def pending_count(self):
        return len(self.craft_queue) - self._q_head

    def process_next(self, inventory):
        if self.pending_count() == 0:
            return None
        item_id, times = self.craft_queue[self._q_head]
        self._q_head += 1
        return self.craft(item_id, inventory, times)

    def process_all(self, inventory):
        results = []
        while self.pending_count() > 0:
            results.append(self.process_next(inventory))
        self.craft_queue, self._q_head = [], 0
        return results

    # ------------------------------------------------------------
    # 5) Recipe Dependency Explorer
    # ------------------------------------------------------------
    def dependency_tree(self, item_id, qty=1):
        """
        Tree متداخل:
        {"item": id, "qty": n, "craftable": bool, "children": [...]}
        """
        node = {"item": item_id, "qty": qty,
                "craftable": item_id in self.recipes, "children": []}
        recipe = self.recipes.get(item_id)
        if recipe:
            # لو الوصفة بتنتج أكتر من قطعة، نحسب عدد مرات التصنيع المطلوبة
            runs = -(-qty // recipe.result_qty)  # ceil
            for ing, ing_qty in recipe.ingredients.items():
                node["children"].append(self.dependency_tree(ing, ing_qty * runs))
        return node

    def explore(self, item_id, qty=1):
        """نسخة نصية شجرية جاهزة للعرض في الـ GUI أو الـ Console."""
        if item_id not in self.graph.vertices():
            return f"Unknown item: {item_id}"
        lines = []
        self._render(self.dependency_tree(item_id, qty), "", True, True, lines)
        return "\n".join(lines)

    def _render(self, node, prefix, is_last, is_root, lines):
        label = f"{node['item']} x{node['qty']}"
        if not node["craftable"]:
            label += "  (raw)"
        if is_root:
            lines.append(label)
            child_prefix = ""
        else:
            lines.append(prefix + ("└── " if is_last else "├── ") + label)
            child_prefix = prefix + ("    " if is_last else "│   ")
        kids = node["children"]
        for i, c in enumerate(kids):
            self._render(c, child_prefix, i == len(kids) - 1, False, lines)

    def raw_materials(self, item_id, qty=1):
        """إجمالي الخامات الأساسية المطلوبة {raw_id: total}."""
        totals = {}
        self._collect_raw(self.dependency_tree(item_id, qty), totals)
        return totals

    def _collect_raw(self, node, totals):
        if not node["children"]:
            totals[node["item"]] = totals.get(node["item"], 0) + node["qty"]
        for c in node["children"]:
            self._collect_raw(c, totals)

    def crafting_order(self, item_id):
        """ترتيب التصنيع الصحيح (Topological Sort) لكل اللي محتاجه المنتج."""
        needed = set(self.graph.ancestors(item_id))
        needed.add(item_id)
        order = self.graph.topological_sort(needed)
        return [i for i in order if i in self.recipes]

    def craftable_items(self, inventory):
        """كل العناصر اللي اللاعب يقدر يصنعها دلوقتي."""
        return [i for i in self.recipes if self.can_craft(i, inventory)]

    # ------------------------------------------------------------
    def _require_recipe(self, item_id):
        if item_id not in self.recipes:
            raise KeyError(f"No recipe for '{item_id}'")
        return self.recipes[item_id]


# ================================================================
# Demo: شغله من فولدر المشروع الرئيسي:  python -m systems.crafting_system
# ================================================================
class _DemoInventory:
    def __init__(self, items):
        self.items = dict(items)

    def get_quantity(self, i):
        return self.items.get(i, 0)

    def remove_item(self, i, q):
        self.items[i] -= q
        if self.items[i] == 0:
            del self.items[i]

    def add_item(self, i, q):
        self.items[i] = self.items.get(i, 0) + q


if __name__ == "__main__":
    cs = CraftingSystem()
    cs.add_recipe("iron_ingot", {"iron_ore": 2, "coal": 1})
    cs.add_recipe("handle", {"wood": 2})
    cs.add_recipe("iron_sword", {"iron_ingot": 3, "handle": 1})

    print(cs.explore("iron_sword"))
    print("Raw:", cs.raw_materials("iron_sword"))
    print("Order:", cs.crafting_order("iron_sword"))

    inv = _DemoInventory({"iron_ore": 6, "coal": 3, "wood": 2})
    print("Can craft sword?", cs.can_craft("iron_sword", inv))
    cs.craft("iron_ingot", inv, 3)
    cs.craft("handle", inv)
    print(cs.craft("iron_sword", inv))
    print(inv.items)
