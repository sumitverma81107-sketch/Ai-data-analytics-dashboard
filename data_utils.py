import pandas as pd


def read_uploaded_file(uploaded_file):
    """Read one CSV, Excel or JSON file."""

    uploaded_file.seek(0)
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        return pd.read_csv(uploaded_file)

    elif filename.endswith(".xlsx"):
        return pd.read_excel(uploaded_file)

    elif filename.endswith(".json"):
        return pd.read_json(uploaded_file)

    else:
        raise ValueError(
            f"Unsupported file format: {uploaded_file.name}"
        )


def load_multiple_files(files, merge_type="Append Rows", join_key=None):
    """Load and merge multiple uploaded files."""

    if not files:
        raise ValueError("Please upload at least one file.")

    dataframes = []

    for uploaded_file in files:
        temp_df = read_uploaded_file(uploaded_file)
        dataframes.append(temp_df)

    if merge_type == "Append Rows":

        result = pd.concat(
            dataframes,
            ignore_index=True,
            sort=False
        )

        return result

    if merge_type == "Join Two Files":

        if len(dataframes) != 2:
            raise ValueError(
                "Join mode requires exactly two files."
            )

        left_df, right_df = dataframes

        if join_key not in left_df.columns:
            raise ValueError("Join key not found in first file.")

        if join_key not in right_df.columns:
            raise ValueError("Join key not found in second file.")

        result = pd.merge(
            left_df,
            right_df,
            on=join_key,
            how="inner",
            suffixes=("_left", "_right")
        )

        return result

    raise ValueError("Invalid merge type.")
