import pandas as pd
import pytest

from msense01.__main__ import main


def _write_workbook(path):
    sheets = {
        "Bucket Data": pd.DataFrame({"shovel": ["Shovel B"]}),
        "BH Data": pd.DataFrame(
            {
                "blasthole_ref_no": ["V1-001", "V1-002"],
                "x_coord": [83570.5, 83571.25],
                "y_coord": [39894.26, 39895.1],
                "z_coord": [961.305, 961.4],
                "bench": [965, 965],
                "blasthole_pattern": [965214, 965214],
                "bh_cu_%": [0.355, 0.334],
                "bh_mo_%": [0.0012, 0.0011],
            }
        ),
        "Column Descriptions": pd.DataFrame({"Column Title": ["shovel"]}),
    }
    with pd.ExcelWriter(path) as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name, index=False)


def test_main_writes_plan_view_html(tmp_path, capsys):
    workbook = tmp_path / "sample.xlsx"
    out = tmp_path / "plan.html"
    _write_workbook(workbook)

    assert main([str(workbook), "--out", str(out)]) == 0

    html = out.read_text(encoding="utf-8")
    assert "plotly" in html.lower()
    assert "x_coord" in html
    assert str(out.resolve()) in capsys.readouterr().out


def test_main_requires_a_workbook_argument():
    with pytest.raises(SystemExit):
        main([])
