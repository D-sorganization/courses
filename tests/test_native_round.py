import math

from scripts import native_round


def test_rivers_bend_second_nine_changes_tee():
    rows = native_round.round_rows("rivers-bend", "White/Gold", "Men", 2)
    assert [r["physical_hole"] for r in rows] == list(range(1, 10)) * 2
    assert rows[0]["tee"] == "White" and rows[9]["tee"] == "Gold"
    assert rows[0]["card_hole"] == 1 and rows[9]["card_hole"] == 10
    assert rows[0]["pin_name"] == rows[9]["pin_name"] == "H01 Pin 2"
    assert rows[0]["tee_name"] != rows[9]["tee_name"]


def test_nine_hole_card_repeats_only_for_test():
    rows = native_round.round_rows("china-creek", "Gold", "Card", 4)
    assert rows[9]["round_hole"] == 10 and rows[9]["card_hole"] == 1
    assert rows[0]["card_yards"] == rows[9]["card_yards"]
    assert all(row["observed_score"] == "" for row in rows)


def test_university_profiles_and_sun_willows():
    rows = native_round.round_rows("new-mexico-state", "Roadrunner", "Card", 1)
    assert sum(row["card_par"] for row in rows) == 74
    men = native_round.round_rows("university-of-idaho", "Gold", "Men", 1)
    women = native_round.round_rows("university-of-idaho", "Gold", "Women", 1)
    assert (men[0]["full_card_rating"], men[0]["full_card_slope"]) == ("69.5", "122")
    assert (women[0]["full_card_rating"], women[0]["full_card_slope"]) == (
        "75.5",
        "130",
    )
    rows = native_round.round_rows("sun-willows", "Red", "Card", 3)
    assert sum(r["card_yards"] for r in rows) == 5433
    assert rows[0]["stroke_index"] == 11
    assert math.isfinite(rows[0]["tee_bearing_deg"])


def test_scorecard_and_modeled_distance_are_separate():
    buck = native_round.round_rows("buckskin", "Blue", "Card", 2)
    assert (buck[5]["card_yards"], buck[5]["modeled_route_yards"]) == (350, 318.9)
    assert (buck[7]["card_yards"], buck[7]["modeled_route_yards"]) == (280, 277.1)
    sun = native_round.round_rows("sun-willows", "Blue", "Card", 3)
    assert (sun[11]["card_yards"], sun[11]["modeled_route_yards"]) == (362, 359.8)
