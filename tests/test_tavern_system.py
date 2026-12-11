from random import Random

from systems.tavern_system import GoblinShift, MimicMatch


def test_match_lock_and_cover():
    game = MimicMatch(Random(1))
    assert not game.flip(0).started
    assert all(card is None for card, _ in game.start().cards)
    other = next(index for index in range(1, len(game.deck)) if game.deck[index] != game.deck[0])
    assert game.flip(0).turns == 0
    assert game.flip(0).turns == 0
    assert game.flip(other).mismatch
    assert game.flip(11).turns == 1
    assert game.cover().cards[0] == (None, "hidden")


def test_match_plays_to_completion_and_can_restart():
    game = MimicMatch(Random(2))
    game.start()
    for trinket in set(game.deck):
        for index, card in enumerate(game.deck):
            if card == trinket:
                state = game.flip(index)
    assert state.finished and state.turns == 6 and state.pairs == 6
    assert all(status == "paired" for _, status in state.cards)
    assert not game.start().finished and game.view().turns == 0


def test_goblin_scores_streak_penalty_and_prevents_double_strike():
    game = GoblinShift(Random(3))
    state = game.start(practice=True)
    assert state.practice
    target = next(index for index, tile in enumerate(state.tiles) if tile in game.GOBLINS)
    assert game.strike(target).score == 2
    assert game.strike(target).score == 2
    second = game.next_wave()
    target = next(index for index, tile in enumerate(second.tiles) if tile in game.GOBLINS)
    assert game.strike(target).score == 5
    game.next_wave()
    game.next_wave()
    assert game.view().streak == 0
    foreman = game.view().tiles.index("foreman")
    assert game.strike(foreman).score == 3


def test_goblin_survives_all_waves_and_can_restart():
    game = GoblinShift(Random(4))
    state = game.start()
    for wave in range(1, state.total_waves + 1):
        assert state.wave == wave
        target = next(index for index, tile in enumerate(state.tiles) if tile in game.GOBLINS)
        game.strike(target)
        state = game.next_wave()
    assert state.state == "finished"
    assert state.score == 80 and state.hits == 15
    assert game.next_wave() == state
    fresh = game.start()
    assert fresh.wave == 1 and fresh.score == 0 and fresh.streak == 0
