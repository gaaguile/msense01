import pandas as pd

from msense01.bucket_plan import build_bucket_plan_payload
from msense01.data import build_bh_plan_view
from msense01.eda import build_eda_payload
from msense01.page import build_report_page


def _bh_frame():
    return pd.DataFrame(
        {
            "blasthole_ref_no": ["V1-001"],
            "x_coord": [83570.5],
            "y_coord": [39894.26],
            "z_coord": [961.305],
            "bench": [965],
            "blasthole_pattern": [965214],
            "bh_cu_%": [0.355],
            "bh_mo_%": [0.0012],
        }
    )


def _bucket_frame():
    return pd.DataFrame(
        {
            "shovel": ["Shovel A"],
            "day": pd.to_datetime(["2021-04-03"]),
            "run_id": [1],
            "dur": [1.5],
            "cugrade": [0.16],
            "mograde": [0.002],
            "x_coord": [84000.5],
            "y_coord": [40000.1],
            "z_coord": [964.5],
        }
    )


def _page(bucket=None):
    bucket = _bucket_frame() if bucket is None else bucket
    return build_report_page(
        build_bh_plan_view(_bh_frame()),
        build_eda_payload(bucket),
        build_bucket_plan_payload(bucket),
    )


def test_page_has_three_tabs_in_order():
    html = _page()

    eda_pos = html.index('data-tab="eda"')
    bh_pos = html.index('data-tab="bh"')
    bucket_pos = html.index('data-tab="bucket"')
    assert eda_pos < bh_pos < bucket_pos
    assert "BH plan view" in html
    assert "Exploratory Analysis" in html
    assert "Bucket Data 3D view" in html


def test_exploratory_tab_is_active_by_default():
    html = _page()

    assert '<button class="active" data-tab="eda">' in html
    assert '<section class="tab active" id="tab-eda">' in html
    assert 'id="tab-bh">' in html and 'class="tab active" id="tab-bh"' not in html


def test_page_embeds_plotly_and_all_sections():
    html = _page()

    assert 'id="tab-bh"' in html
    assert 'id="tab-eda"' in html
    assert 'id="tab-bucket"' in html
    assert 'id="bh-plan-view"' in html
    assert 'id="bp-plot"' in html
    assert "Plotly" in html  # plotly.js incrustado, sin CDN


def test_bucket_plan_data_is_embedded_as_json():
    html = _page()

    assert "const BP = {" in html
    assert '"shovels":["Shovel A"]' in html


def test_bucket_tab_starts_in_top_down_plan_view():
    html = _page()

    assert "camera: { eye: { x: 0, y: 0, z: 2.5 }, up: { x: 0, y: 1, z: 0 } }" in html
    assert "title: BP.cuLegend" in html  # título de la barra tomado de los datos


def test_bucket_hover_shows_cugrade_and_mograde():
    html = _page()

    assert "customdata: cu.map((c, i) => [c, mo[i]])" in html
    assert "cugrade: %{customdata[0]:.3f}" in html
    assert "mograde: %{customdata[1]:.3f}" in html


def test_eda_data_is_embedded_as_json():
    html = _page()

    assert "const EDA = {" in html
    assert '"Shovel A|All"' in html


def test_script_data_cannot_close_the_script_tag():
    bucket = _bucket_frame()
    bucket["shovel"] = "Shovel </script>"
    html = _page(bucket)

    assert "Shovel </script>" not in html
    assert "Shovel <\\/script>" in html
