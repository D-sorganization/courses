import math

import pytest

from scripts import putting_check


def plane(x, z):
    return 40 + 0.03 * x - 0.01 * z


def test_mesh_sampling_and_opposed_putts_on_a_known_plane():
    vertices = [(x, plane(x, z), z) for x, z in [(-4, -4), (4, -4), (4, 4), (-4, 4)]]
    surface = putting_check.GreenSurface(vertices, [(0, 1, 2), (3, 2, 0)])
    # The origin sits on the edge shared by two oppositely wound triangles.
    result = putting_check.measure(surface, (0, 40, 0))
    assert result["cup_plane_grade_pct"] == pytest.approx(math.sqrt(10), abs=0.001)
    assert result["plane_downhill_bearing_deg"] == pytest.approx(288.4349, abs=0.01)
    for start, sign in (("putt_a", 1), ("putt_b", -1)):
        x, z = result[start + "_start_x_m"], result[start + "_start_z_m"]
        assert math.hypot(x, z) == pytest.approx(1.5, abs=0.001)
        assert result[start + "_start_above_cup_mm"] == pytest.approx(
            1000 * (plane(x, z) - 40), abs=0.06
        )
        assert sign * result[start + "_start_above_cup_mm"] > 0
    assert result["putt_a_start_x_m"] == -result["putt_b_start_x_m"]
    with pytest.raises(ValueError, match="green"):
        surface.height(10, 10)


def test_dish_and_flat_do_not_invent_uphill_and_putt_as():
    for fn in (lambda x, z: 40, lambda x, z: 40 + 0.01 * (x * x + z * z)):
        vertices = [(0, 40, 0)] + [
            (x, fn(x, z), z) for x, z in [(-4, -4), (4, -4), (4, 4), (-4, 4)]
        ]
        surface = putting_check.GreenSurface(
            vertices, [(0, i, 1 + i % 4) for i in range(1, 5)]
        )
        row = putting_check.measure(surface, (0, 40, 0))
        assert row["plane_downhill_bearing_deg"] == ""
        direction = "level" if fn(1, 1) == 40 else "downhill"
        assert (
            row["putt_a_direction_to_cup"]
            == row["putt_b_direction_to_cup"]
            == direction
        )
        assert math.dist(
            (row["putt_a_start_x_m"], row["putt_a_start_z_m"]),
            (row["putt_b_start_x_m"], row["putt_b_start_z_m"]),
        ) == pytest.approx(3, abs=0.001)


def test_packaged_polson_cup_on_real_triangles():
    rows = putting_check.course_rows("polson-bay-championship")
    assert len(rows) == 72
    target = next(r for r in rows if r["hole"] == 13 and str(r["pin"]) == "2")
    assert target["cup_plane_grade_pct"] == pytest.approx(3.0, abs=0.01)
    assert target["max_half_metre_grade_pct"] == pytest.approx(3.644, abs=0.005)
    assert target["putt_a_start_above_cup_mm"] > 0 > target["putt_b_start_above_cup_mm"]
    assert all(r["observed_roll_and_cup"] == "" for r in rows)
