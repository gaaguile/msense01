import pandas as pd
import pytest

from msense01.__main__ import main


def _write_workbook(path):
    sheets = {
        "Bucket Data": pd.DataFrame(
            {
                "shovel": ["Shovel A", "Shovel B"],
                "day": pd.to_datetime(["2021-04-03", "2021-04-03"]),
                "run_id": [1, 2],
                "dur": [1.5, 2.5],
                "cugrade": [0.16, 0.17],
                "mograde": [0.002, 0.003],
                "x_coord": [84000.5, 84001.25],
                "y_coord": [40000.1, 40001.4],
                "z_coord": [964.5, 965.1],
            }
        ),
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
        "Column Descriptions": pd.DataFrame(
            {"Column Title": ["cugrade"], "Description": ["SS predicted copper grade"]}
        ),
    }
    with pd.ExcelWriter(path) as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name, index=False)


def test_main_writes_page_with_all_three_tabs(tmp_path, capsys):
    workbook = tmp_path / "sample.xlsx"
    out = tmp_path / "report.html"
    _write_workbook(workbook)

    assert main([str(workbook), "--out", str(out)]) == 0

    html = out.read_text(encoding="utf-8")
    assert "BH plan view" in html
    assert "Exploratory Analysis" in html
    assert "Bucket Data plan view" in html
    assert "const BP = {" in html
    assert "bh-plan-view" in html
    assert "Shovel A" in html
    assert str(out.resolve()) in capsys.readouterr().out


def test_main_requires_a_workbook_argument():
    with pytest.raises(SystemExit):
        main([])
