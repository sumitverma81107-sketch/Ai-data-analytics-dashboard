
import streamlit as st
import pandas as pd
import plotly.express as px

from data_utils import load_multiple_files, read_uploaded_file
from pivot_utils import generate_pivot_table
from reports import (
    create_excel_report,
    create_pdf_report,
    create_powerpoint_report
)


st.set_page_config(
    page_title="AI Data Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)


def apply_advanced_condition(data, column, operator, value=None):
    series = data[column]

    if operator == "Is Empty":
        return data[series.isna() | (series.astype(str).str.strip() == "")]

    if operator == "Is Not Empty":
        return data[series.notna() & (series.astype(str).str.strip() != "")]

    if operator == "Contains":
        return data[
            series.astype(str).str.contains(
                str(value), case=False, na=False, regex=False
            )
        ]

    if operator in ["Greater Than", "Less Than"]:
        numeric_series = pd.to_numeric(series, errors="coerce")
        numeric_value = float(value)

        if operator == "Greater Than":
            return data[numeric_series > numeric_value]

        return data[numeric_series < numeric_value]

    if operator == "Equals":
        if pd.api.types.is_numeric_dtype(series):
            return data[pd.to_numeric(series, errors="coerce") == float(value)]
        return data[series.astype(str) == str(value)]

    if operator == "Not Equals":
        if pd.api.types.is_numeric_dtype(series):
            return data[pd.to_numeric(series, errors="coerce") != float(value)]
        return data[series.astype(str) != str(value)]

    return data


st.title("📊 Advanced Data Analytics Dashboard")
st.caption("Upload • Search • Filter • Pivot • Visualize • Reports")

# --------------------------------------------------
# MULTIPLE FILE UPLOAD AND MERGE
# --------------------------------------------------

st.header("📁 Upload and Merge Files")

uploaded_files = st.file_uploader(
    "Upload CSV, Excel or JSON files",
    type=["csv", "xlsx", "json"],
    accept_multiple_files=True
)

if uploaded_files:

    try:
        if len(uploaded_files) == 1:
            df = read_uploaded_file(uploaded_files[0])

        else:
            merge_type = st.selectbox(
                "Choose merge method",
                ["Append Rows", "Join Two Files"],
                key="merge_type"
            )

            if merge_type == "Append Rows":
                df = load_multiple_files(
                    uploaded_files,
                    merge_type="Append Rows"
                )

            else:
                if len(uploaded_files) != 2:
                    st.warning(
                        "Join Two Files requires exactly two uploaded files."
                    )
                    st.stop()

                left_df = read_uploaded_file(uploaded_files[0])
                right_df = read_uploaded_file(uploaded_files[1])

                common_columns = [
                    col for col in left_df.columns
                    if col in right_df.columns
                ]

                if not common_columns:
                    st.error("No common column found for joining.")
                    st.stop()

                join_key = st.selectbox(
                    "Select common column",
                    common_columns,
                    key="join_key"
                )

                df = load_multiple_files(
                    uploaded_files,
                    merge_type="Join Two Files",
                    join_key=join_key
                )

        if df.empty or len(df.columns) == 0:
            st.warning("Your file has no data.")
            st.stop()

        st.success(
            f"Data loaded successfully! {len(df)} records found."
        )

        original_df = df.copy()

        # --------------------------------------------------
        # GLOBAL SEARCH
        # --------------------------------------------------

        st.header("🔎 Search Data")

        search = st.text_input(
            "Search across all columns",
            placeholder="Search Harsh, Delhi, IT..."
        )

        if search:
            mask = original_df.astype(str).apply(
                lambda col: col.str.contains(
                    search,
                    case=False,
                    na=False,
                    regex=False
                )
            ).any(axis=1)

            df = df[mask]

        # --------------------------------------------------
        # EXISTING MULTI-COLUMN FILTERS
        # --------------------------------------------------

        st.header("🎯 Advanced Multi-Column Filters")

        filter_columns = st.multiselect(
            "Select columns to filter",
            options=list(original_df.columns),
            help="Select multiple columns together."
        )

        for col in filter_columns:

            st.markdown(f"**Filter: {col}**")

            if pd.api.types.is_numeric_dtype(original_df[col]):

                numeric_data = original_df[col].dropna()

                if numeric_data.empty:
                    continue

                minimum = float(numeric_data.min())
                maximum = float(numeric_data.max())

                if minimum == maximum:
                    df = df[df[col] == minimum]
                    st.caption(f"Value: {minimum}")

                else:
                    selected_range = st.slider(
                        f"Choose range for {col}",
                        min_value=minimum,
                        max_value=maximum,
                        value=(minimum, maximum),
                        key=f"filter_{col}"
                    )

                    df = df[
                        df[col].between(
                            selected_range[0],
                            selected_range[1]
                        )
                    ]

            else:
                options = sorted(
                    original_df[col]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                selected_values = st.multiselect(
                    f"Choose values for {col}",
                    options=options,
                    key=f"values_{col}"
                )

                if selected_values:
                    df = df[df[col].astype(str).isin(selected_values)]

        # --------------------------------------------------
        # NEW ADVANCED FILTER BUILDER
        # --------------------------------------------------

        st.subheader("🧩 Advanced Filter Builder")

        enable_advanced = st.checkbox(
            "Enable custom filter conditions",
            value=False
        )

        if enable_advanced:

            number_of_conditions = st.number_input(
                "Number of conditions",
                min_value=1,
                max_value=5,
                value=1,
                step=1,
                key="advanced_condition_count"
            )

            filter_logic = st.radio(
                "Combine conditions using",
                ["AND", "OR"],
                horizontal=True,
                key="advanced_logic"
            )

            condition_results = []

            for i in range(int(number_of_conditions)):

                st.markdown(f"**Condition {i + 1}**")

                col1, col2, col3 = st.columns(3)

                with col1:
                    selected_column = st.selectbox(
                        "Column",
                        list(original_df.columns),
                        key=f"advanced_column_{i}"
                    )

                with col2:
                    operator = st.selectbox(
                        "Condition",
                        [
                            "Equals",
                            "Not Equals",
                            "Contains",
                            "Greater Than",
                            "Less Than",
                            "Is Empty",
                            "Is Not Empty"
                        ],
                        key=f"advanced_operator_{i}"
                    )

                value = None

                if operator not in ["Is Empty", "Is Not Empty"]:

                    with col3:
                        if operator in ["Greater Than", "Less Than"]:
                            value = st.number_input(
                                "Value",
                                value=0.0,
                                key=f"advanced_numeric_value_{i}"
                            )

                        else:
                            value = st.text_input(
                                "Value",
                                key=f"advanced_text_value_{i}"
                            )

                condition_df = apply_advanced_condition(
                    df,
                    selected_column,
                    operator,
                    value
                )

                condition_results.append(
                    set(condition_df.index)
                )

            if condition_results:
                if filter_logic == "AND":
                    matching_indices = set.intersection(
                        *condition_results
                    )
                else:
                    matching_indices = set.union(
                        *condition_results
                    )

                df = df.loc[df.index.isin(matching_indices)]

        # --------------------------------------------------
        # FILTER RESET
        # --------------------------------------------------

        if st.button("🔄 Reset Search and Filters"):
            st.rerun()

        # --------------------------------------------------
        # KPI CARDS
        # --------------------------------------------------

        st.header("📈 Data Summary")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Records", len(original_df))
        c2.metric("Filtered Records", len(df))
        c3.metric("Total Columns", len(original_df.columns))
        c4.metric(
            "Missing Values",
            int(df.isna().sum().sum())
        )

        # --------------------------------------------------
        # COLUMN SELECTION
        # --------------------------------------------------

        st.header("📋 Select Columns")

        selected_columns = st.multiselect(
            "Choose columns you want to display",
            options=list(df.columns),
            default=list(df.columns),
            key="display_columns"
        )

        if not selected_columns:
            st.warning("Please select at least one column.")
            st.stop()

        # --------------------------------------------------
        # ROW SELECTION AND DATA TABLE
        # --------------------------------------------------

        st.header("🔢 Select Number of Rows")

        if df.empty:
            st.warning("No records match your filters.")
            st.stop()

        row_limit = st.slider(
            "How many rows do you want to display?",
            min_value=1,
            max_value=len(df),
            value=min(100, len(df))
        )

        display_df = df[selected_columns].head(row_limit)

        st.caption(
            f"Displaying {len(display_df)} rows "
            f"out of {len(df)} filtered rows."
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            height=400
        )

        # --------------------------------------------------
        # EXISTING MULTIPLE GRAPH DASHBOARD
        # --------------------------------------------------

        st.header("📊 Custom Multi-Graph Dashboard")

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        all_columns = list(df.columns)

        if numeric_columns:

            number_of_charts = st.number_input(
                "How many graphs do you want?",
                min_value=1,
                max_value=12,
                value=4,
                step=1
            )

            layout_columns = st.selectbox(
                "Choose Dashboard Layout",
                [1, 2, 3],
                index=1,
                format_func=lambda x: f"{x} Column(s)"
            )

            chart_types = [
                "Bar Chart",
                "Line Chart",
                "Area Chart",
                "Pie Chart",
                "Doughnut Chart",
                "Scatter Plot",
                "Histogram",
                "Box Plot",
                "Violin Plot"
            ]

            for i in range(int(number_of_charts)):

                if i % layout_columns == 0:
                    chart_columns = st.columns(layout_columns)

                with chart_columns[i % layout_columns]:

                    st.subheader(f"📈 Graph {i + 1}")

                    chart_type = st.selectbox(
                        "Graph Type",
                        chart_types,
                        key=f"chart_type_{i}"
                    )

                    y_axis = st.selectbox(
                        "Y Axis",
                        numeric_columns,
                        key=f"y_axis_{i}"
                    )

                    if chart_type == "Histogram":

                        fig = px.histogram(
                            df,
                            x=y_axis,
                            title=f"Distribution of {y_axis}"
                        )

                    else:

                        x_axis = st.selectbox(
                            "X Axis / Category",
                            all_columns,
                            key=f"x_axis_{i}"
                        )

                        if chart_type == "Bar Chart":
                            fig = px.bar(df, x=x_axis, y=y_axis)

                        elif chart_type == "Line Chart":
                            fig = px.line(df, x=x_axis, y=y_axis)

                        elif chart_type == "Area Chart":
                            fig = px.area(df, x=x_axis, y=y_axis)

                        elif chart_type == "Pie Chart":
                            fig = px.pie(
                                df, names=x_axis, values=y_axis
                            )

                        elif chart_type == "Doughnut Chart":
                            fig = px.pie(
                                df,
                                names=x_axis,
                                values=y_axis,
                                hole=0.5
                            )

                        elif chart_type == "Scatter Plot":
                            fig = px.scatter(
                                df, x=x_axis, y=y_axis
                            )

                        elif chart_type == "Box Plot":
                            fig = px.box(
                                df, x=x_axis, y=y_axis
                            )

                        elif chart_type == "Violin Plot":
                            fig = px.violin(
                                df, x=x_axis, y=y_axis, box=True
                            )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                        key=f"custom_graph_{i}"
                    )

        else:
            st.info(
                "Please upload a dataset with numeric columns "
                "to create graphs."
            )

        # --------------------------------------------------
        # NEW PIVOT TABLE GENERATOR
        # --------------------------------------------------

        st.header("📊 Pivot Table Generator")

        if numeric_columns:

            pivot_col1, pivot_col2 = st.columns(2)

            with pivot_col1:
                pivot_index = st.selectbox(
                    "Select Row / Index",
                    all_columns,
                    key="pivot_index"
                )

                pivot_value = st.selectbox(
                    "Select Numeric Value",
                    numeric_columns,
                    key="pivot_value"
                )

            with pivot_col2:
                aggregation = st.selectbox(
                    "Aggregation",
                    ["sum", "mean", "count", "min", "max", "median"],
                    key="pivot_aggregation"
                )

                pivot_column_options = ["None"] + all_columns

                pivot_column = st.selectbox(
                    "Optional Column Grouping",
                    pivot_column_options,
                    key="pivot_column"
                )

            if st.button("Generate Pivot Table"):

                try:
                    selected_pivot_column = (
                        None if pivot_column == "None"
                        else pivot_column
                    )

                    pivot_result = generate_pivot_table(
                        df,
                        pivot_index,
                        pivot_value,
                        aggregation,
                        selected_pivot_column
                    )

                    st.session_state["pivot_result"] = pivot_result

                except Exception as error:
                    st.error(f"Pivot error: {error}")

            if "pivot_result" in st.session_state:

                st.subheader("Generated Pivot Table")

                st.dataframe(
                    st.session_state["pivot_result"],
                    use_container_width=True
                )

                pivot_csv = st.session_state[
                    "pivot_result"
                ].to_csv(index=False).encode("utf-8-sig")

                st.download_button(
                    "Download Pivot Table CSV",
                    data=pivot_csv,
                    file_name="pivot_table.csv",
                    mime="text/csv",
                    key="pivot_csv_download"
                )

        else:
            st.info("Pivot Table requires at least one numeric column.")

        # --------------------------------------------------
        # EXPORT CSV + EXCEL + PDF + POWERPOINT
        # --------------------------------------------------

        st.header("⬇️ Export Data and Reports")

        export_df = df[selected_columns].copy()

        csv_data = export_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        excel_data = create_excel_report(export_df)
        pdf_data = create_pdf_report(export_df)
        ppt_data = create_powerpoint_report(export_df)

        export_col1, export_col2 = st.columns(2)

        with export_col1:
            st.download_button(
                "📄 Download CSV",
                data=csv_data,
                file_name="filtered_data.csv",
                mime="text/csv",
                key="download_csv"
            )

            st.download_button(
                "📗 Download Excel",
                data=excel_data,
                file_name="analytics_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_excel"
            )

        with export_col2:
            st.download_button(
                "📕 Download PDF",
                data=pdf_data,
                file_name="analytics_report.pdf",
                mime="application/pdf",
                key="download_pdf"
            )

            st.download_button(
                "📊 Download PowerPoint",
                data=ppt_data,
                file_name="analytics_report.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                key="download_ppt"
            )

    except Exception as error:
        st.error(f"Error: {error}")

else:

    st.info(
        "Upload your CSV, Excel or JSON file "
        "to start analysing your data."
    )

    st.markdown("""
    ### Dashboard Features

    - Multiple file upload and merge
    - Global search
    - Multiple column filtering
    - Advanced filter builder
    - Numeric range filtering
    - KPI data summary
    - Custom row and column selection
    - 9 interactive graph types
    - Pivot Table Generator
    - CSV, Excel, PDF and PowerPoint reports
    """)
