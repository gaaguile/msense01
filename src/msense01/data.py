"""Load the sheets used from the new-hire workbook."""

from typing import Dict, Union
from pathlib import Path

import pandas as pd

SHEET_NAMES = ("Bucket Data", "BH Data", "Column Descriptions")


def load_sheets(path: Union[str, Path]) -> Dict[str, pd.DataFrame]:
    """Read the Bucket Data, BH Data and Column Descriptions sheets.

    Returns a dict keyed by sheet name. Raises ValueError if the workbook
    lacks one of the sheets (pandas reports which one).
    """
    return pd.read_excel(path, sheet_name=list(SHEET_NAMES))
