import pandas as pd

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
        }
    )


def _page():
    return build_report_page(build_bh_plan_view(_bh_frame()), build_eda_payload(_bucket_frame()))


def test_page_has_both_tabs_in_order():
    html = _page()

    bh_pos = html.index('data-tab="bh"')
    eda_pos = html.index('data-tab="eda"')
    assert bh_pos < eda_pos
    assert "BH plan view" in html
    assert "Exploratory Analysis" in html


def test_page_embeds_plotly_and_both_sections():
    html = _page()

    assert 'id="tab-bh"' in html
    assert 'id="tab-eda"' in html
    assert 'id="bh-plan-view"' in html
    assert "Plotly" in html  # plotly.js incrustado, sin CDN


def test_eda_data_is_embedded_as_json():
    html = _page()

    assert "const EDA = {" in html
    assert '"Shovel A|All"' in html


def test_script_data_cannot_close_the_script_tag():
    bucket = _bucket_frame()
    bucket["shovel"] = "Shovel </script>"
    html = build_report_page(build_bh_plan_view(_bh_frame()), build_eda_payload(bucket))

    assert "Shovel </script>" not in html
    assert "Shovel <\\/script>" in html
