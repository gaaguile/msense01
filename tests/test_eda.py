import warnings

import pandas as pd

from msense01.eda import build_eda_payload, load_descriptions


def _bucket_sample():
    return pd.DataFrame(
        {
            "shovel": ["Shovel A", "Shovel A", "Shovel B"],
            "day": pd.to_datetime(["2021-04-03", "2021-04-10", "2021-04-03"]),
            "run_id": [1, 2, 3],
            "x_coord": [83570.5, 83571.0, 83572.0],
            "y_coord": [39894.2, 39895.0, 39896.0],
            "z_coord": [961.3, 961.4, 961.5],
            "bench": [965, 965, 965],
            "valid_bh_num": [28, 19, 45],
            "dur": [1.0, 2.0, 3.0],
            "cugrade": [0.1, 0.3, 0.5],
        }
    )


def test_shovels_and_days_include_all_option():
    payload = build_eda_payload(_bucket_sample())

    assert payload["shovels"] == ["All", "Shovel A", "Shovel B"]
    assert payload["days"] == ["All", "2021-04-03", "2021-04-10"]


def test_identifier_and_position_columns_are_excluded():
    payload = build_eda_payload(_bucket_sample())

    assert "cugrade" in payload["columns"]
    assert "dur" in payload["columns"]
    for excluded in ["run_id", "x_coord", "y_coord", "z_coord", "bench", "valid_bh_num"]:
        assert excluded not in payload["columns"]


def test_stats_per_shovel_and_all():
    payload = build_eda_payload(_bucket_sample())

    row = next(r for r in payload["stats"]["Shovel A|All"] if r[0] == "cugrade")
    # [column, count, mean, std, min, median, max, missing]
    assert row[1] == 2
    assert row[2] == 0.2
    assert row[4] == 0.1
    assert row[6] == 0.3


def test_all_empty_column_gives_none_without_warnings():
    bucket = _bucket_sample()
    bucket["pred_lh_ft"] = [None, None, 660.0]  # Shovel A sin datos en esta columna
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        payload = build_eda_payload(bucket)

    row = next(r for r in payload["stats"]["Shovel A|All"] if r[0] == "pred_lh_ft")
    assert row[1] == 0  # count
    assert row[2] is None  # mean
    assert payload["means"]["2021-04-03"]["Shovel A"]["pred_lh_ft"] is None


def test_empty_combinations_are_skipped():
    payload = build_eda_payload(_bucket_sample())

    assert "Shovel B|2021-04-10" not in payload["stats"]
    assert "Shovel B|2021-04-03" in payload["stats"]


def test_descriptions_are_attached_to_columns():
    sheet = pd.DataFrame(
        {
            "Column Title": ["cugrade", "dur", "run_id"],
            "Description": ["SS predicted copper grade", "Valid reading time", "Unique run ID"],
        }
    )
    payload = build_eda_payload(_bucket_sample(), load_descriptions(sheet))

    assert payload["descriptions"] == {
        "cugrade": "SS predicted copper grade",
        "dur": "Valid reading time",
    }


def test_column_without_description_is_left_out():
    payload = build_eda_payload(_bucket_sample(), {"dur": "Valid reading time"})

    assert "cugrade" not in payload["descriptions"]


def test_load_descriptions_skips_blank_rows():
    sheet = pd.DataFrame(
        {"Column Title": ["cugrade", None], "Description": ["SS predicted copper grade", "orphan"]}
    )

    assert load_descriptions(sheet) == {"cugrade": "SS predicted copper grade"}


def test_means_by_shovel_for_a_day():
    payload = build_eda_payload(_bucket_sample())

    assert payload["means"]["2021-04-03"]["Shovel B"]["cugrade"] == 0.5
    assert payload["means"]["2021-04-03"]["Shovel A"]["cugrade"] == 0.1
