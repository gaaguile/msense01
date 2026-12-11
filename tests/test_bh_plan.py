import pandas as pd

from msense01.data import GRADE_COLUMNS, build_bh_plan_view


def _bh_sample():
    return pd.DataFrame(
        {
            "blasthole_ref_no": ["V1-001", "V1-002", "V2-001"],
            "x_coord": [83570.5, 83571.25, 84000.0],
            "y_coord": [39894.26, 39895.1, 40200.75],
            "z_coord": [961.305, 961.4, 965.0],
            "bench": [965, 965, 970],
            "blasthole_pattern": [965214, 965214, 970101],
            "bh_cu_%": [0.355, 0.334, 0.9],
            "bh_mo_%": [0.0012, None, 0.0041],
        }
    )


def test_one_trace_per_bench():
    fig = build_bh_plan_view(_bh_sample())

    assert [t.name for t in fig.data] == ["Bench 965", "Bench 970"]


def test_hover_shows_full_values_and_pattern():
    fig = build_bh_plan_view(_bh_sample())

    template = fig.data[0].hovertemplate
    assert "blasthole_pattern=" in template
    assert "x_coord=%{x}" in template
    assert "y_coord=%{y}" in template
    assert "z_coord=" in template
    assert "%{x:" not in template  # sin formato de redondeo en las coordenadas


def test_bench_dropdown_has_no_all_option():
    fig = build_bh_plan_view(_bh_sample())
    bench_menu = fig.layout.updatemenus[1]

    labels = [b.label for b in bench_menu.buttons]
    assert labels == ["Bench 965", "Bench 970"]


def test_grade_dropdown_switches_colour_column():
    fig = build_bh_plan_view(_bh_sample())
    grade_menu = fig.layout.updatemenus[0]

    assert [b.label for b in grade_menu.buttons] == list(GRADE_COLUMNS)
    mo_colors = grade_menu.buttons[1].args[0]["marker.color"]
    assert mo_colors[0][0] == 0.0012
    assert pd.isna(mo_colors[0][1])  # el valor de Mo faltante sigue faltante
    assert mo_colors[1] == [0.0041]


def test_legends_describe_cu_and_mo_from_assay():
    fig = build_bh_plan_view(_bh_sample())

    cu_title = fig.data[0].marker.colorbar.title.text
    assert cu_title.startswith("bh_cu_%: Copper %")
    assert "from laboratory assay" in cu_title

    mo_title = fig.layout.updatemenus[0].buttons[1].args[0]["marker.colorbar.title"]
    assert mo_title.startswith("bh_mo_%: Molybdenum %")
    assert "from laboratory assay" in mo_title


def test_grade_colours_run_red_low_to_blue_high():
    fig = build_bh_plan_view(_bh_sample())

    for trace in fig.data:
        scale = trace.marker.colorscale
        assert scale[0][1] == "red"  # ley más baja
        assert scale[-1][1] == "blue"  # ley más alta


def test_axes_show_whole_numbers_in_full():
    fig = build_bh_plan_view(_bh_sample())

    assert fig.layout.xaxis.tickformat == "d"
    assert fig.layout.yaxis.tickformat == "d"
