"""Load quest definitions and save the character's quest journal."""

from core.quests.quest import Quest
from core.quests.quest_objective import QuestObjective
from core.quests.quest_reward import QuestReward


def definitions(connection, item_by_id):
    dependencies, requirements, rewards, objectives = {}, {}, {}, {}
    for row in connection.execute("SELECT * FROM QuestObjective ORDER BY QuestID, Position"):
        objectives.setdefault(row["QuestID"], []).append(QuestObjective(
            row["Kind"], row["Target"], row["Amount"], row["Label"], row["Landmark"],
        ))
    for row in connection.execute("SELECT * FROM QuestDependency ORDER BY PrerequisiteID"):
        dependencies.setdefault(row["QuestID"], []).append(row["PrerequisiteID"])
    for row in connection.execute("SELECT * FROM QuestRequirement ORDER BY ItemID"):
        requirements.setdefault(row["QuestID"], []).append((item_by_id(row["ItemID"]), row["Quantity"]))
    for row in connection.execute("SELECT * FROM QuestRewards ORDER BY ID"):
        rewards.setdefault(row["QuestID"], []).append(QuestReward(
            row["ID"], item_by_id(row["ItemID"]), row["Quantity"]
        ))
    return tuple(
        Quest(row["QuestID"], row["Name"], row["Description"] or "", row["DifficultyName"],
              row["DefaultPriority"], row["RequiredLevel"], row["RewardXP"], row["RewardGold"],
              rewards.get(row["QuestID"]), dependencies.get(row["QuestID"], ()),
              requirements.get(row["QuestID"], ()), objectives.get(row["QuestID"], ()), row["Resident"])
        for row in connection.execute("""
            SELECT q.*, d.DifficultyName, d.DefaultPriority, g.Resident FROM Quest q
            JOIN QuestDifficulty d ON d.DifficultyID = q.DifficultyID
            LEFT JOIN QuestGiver g ON g.QuestID = q.QuestID ORDER BY q.QuestID
        """)
    )


def load(connection, character_id):
    return tuple((row["QuestID"], row["StatusName"]) for row in connection.execute("""
        SELECT q.QuestID, s.StatusName FROM CharacterQuest q
        JOIN QuestStatus s ON s.StatusID = q.StatusID
        WHERE q.CharacterID = ? ORDER BY q.ID
    """, (character_id,)))


def save(connection, character_id, journal):
    connection.execute("DELETE FROM CharacterQuest WHERE CharacterID = ?", (character_id,))
    connection.executemany("""
        INSERT INTO CharacterQuest (CharacterID, QuestID, StatusID)
        VALUES (?, ?, (SELECT StatusID FROM QuestStatus WHERE StatusName = ?))
    """, ((character_id, quest, status) for quest, status in journal))
