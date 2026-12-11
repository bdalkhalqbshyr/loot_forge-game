"""Map relational recipe data to the shared domain models."""

from core.recipes.recipe import Recipe
from core.recipes.recipe_material import RecipeMaterial


def load(connection, item_by_id):
    materials = {}
    for row in connection.execute("SELECT * FROM RecipesMaterials ORDER BY ID"):
        materials.setdefault(row["RecipeID"], []).append(RecipeMaterial(
            row["ID"], item_by_id(row["RequiredMaterial"]), row["RequiredQuantity"]
        ))
    return tuple(
        Recipe(row["RecipeID"], item_by_id(row["ResultItem"]), row["ResultQuantity"],
               row["CraftingTime"], materials.get(row["RecipeID"], ()))
        for row in connection.execute("SELECT * FROM Recipes ORDER BY RecipeID")
    )
