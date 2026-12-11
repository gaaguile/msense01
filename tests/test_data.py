import pandas as pd
import pytest

from msense01.data import SHEET_NAMES, load_sheets


def _write_workbook(path, sheets):
    with pd.ExcelWriter(path) as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name, index=False)


def test_load_sheets_returns_the_three_sheets(tmp_path):
    path = tmp_path / "sample.xlsx"
    _write_workbook(
        path,
        {
            "Bucket Data": pd.DataFrame({"shovel": ["Shovel B"], "cugrade": [0.16]}),
            "BH Data": pd.DataFrame({"blasthole_num": [52], "bh_cu_%": [0.355]}),
            "Column Descriptions": pd.DataFrame(
                {"Column Title": ["shovel"], "Description": ["Shovel ID"]}
            ),
        },
    )

    sheets = load_sheets(path)

    assert set(sheets) == set(SHEET_NAMES)
    assert sheets["Bucket Data"]["shovel"].tolist() == ["Shovel B"]
    assert sheets["BH Data"]["bh_cu_%"].tolist() == [0.355]
    assert sheets["Column Descriptions"].shape == (1, 2)


def test_load_sheets_fails_when_a_sheet_is_missing(tmp_path):
    path = tmp_path / "partial.xlsx"
    _write_workbook(path, {"Bucket Data": pd.DataFrame({"shovel": ["Shovel B"]})})

    with pytest.raises(ValueError):
        load_sheets(path)
