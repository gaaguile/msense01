import pandas as pd

from msense01.bucket_plan import NO_DAY, build_bucket_plan_payload


def _bucket():
    return pd.DataFrame(
        {
            "shovel": ["Shovel B", "Shovel A", "Shovel A", "Shovel A"],
            "day": pd.to_datetime(["2021-04-10", "2021-04-03", None, "2021-04-03"]),
            "x_coord": [84001.25, 83999.5, 84000.0, 84002.75],
            "y_coord": [40001.4, 40000.1, 40002.0, 40003.5],
            "z_coord": [965.123, 964.5, 964.75, 965.0],
            "cugrade": [0.5, 0.16, 0.2, 0.3],
            "mograde": [0.002, 0.003, 0.004, 0.005],
        }
    )


def test_payload_keeps_full_coordinates_and_grades():
    payload = build_bucket_plan_payload(_bucket())

    assert payload["x"] == [84001.25, 83999.5, 84000.0, 84002.75]
    assert payload["y"] == [40001.4, 40000.1, 40002.0, 40003.5]
    assert payload["z"] == [965.123, 964.5, 964.75, 965.0]
    assert payload["cu"] == [0.5, 0.16, 0.2, 0.3]
    assert payload["mo"] == [0.002, 0.003, 0.004, 0.005]


def test_shovels_and_days_are_sorted_and_indexed():
    payload = build_bucket_plan_payload(_bucket())

    assert payload["shovels"] == ["Shovel A", "Shovel B"]
    # "(no day)" se ordena antes que las fechas porque "(" va antes que "2".
    assert payload["days"] == [NO_DAY, "2021-04-03", "2021-04-10"]
    assert payload["s"] == [1, 0, 0, 0]
    assert payload["d"] == [2, 1, 0, 1]


def test_grade_ranges_come_from_the_data():
    payload = build_bucket_plan_payload(_bucket())

    assert payload["cuMin"] == 0.16
    assert payload["cuMax"] == 0.5
    assert payload["moMin"] == 0.002
    assert payload["moMax"] == 0.005


def test_cugrade_legend_uses_the_column_description():
    payload = build_bucket_plan_payload(
        _bucket(), {"cugrade": "SS predicted copper grade"}
    )

    assert payload["cuLegend"] == "cugrade:<br>SS predicted copper grade"


def test_cugrade_legend_falls_back_to_the_column_name():
    assert build_bucket_plan_payload(_bucket())["cuLegend"] == "cugrade"


def test_rows_without_coordinates_or_grades_are_dropped():
    bucket = _bucket()
    bucket.loc[0, "x_coord"] = None
    bucket.loc[1, "cugrade"] = None

    payload = build_bucket_plan_payload(bucket)

    assert len(payload["x"]) == 2
    assert payload["cu"] == [0.2, 0.3]
