import pandas as pd


def generate_pivot_table(
    df,
    index_column,
    value_column,
    aggregation="sum",
    columns_column=None
):
    """Generate a pivot table from selected columns."""

    allowed_aggregations = [
        "sum",
        "mean",
        "count",
        "min",
        "max",
        "median"
    ]

    if aggregation not in allowed_aggregations:
        raise ValueError("Invalid aggregation method.")

    if index_column not in df.columns:
        raise ValueError("Invalid index column.")

    if value_column not in df.columns:
        raise ValueError("Invalid value column.")

    pivot = pd.pivot_table(
        df,
        index=index_column,
        columns=columns_column,
        values=value_column,
        aggfunc=aggregation,
        fill_value=0
    )

    return pivot.reset_index()
