
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="AI Data Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Advanced Data Analytics Dashboard")
st.caption("Upload • Search • Multi-filter • Visualize • Export")

uploaded_file = st.file_uploader(
    "Upload CSV, Excel or JSON file",
    type=["csv", "xlsx", "json"]
)

if uploaded_file:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.lower().endswith(".xlsx"):
            df = pd.read_excel(uploaded_file)
        else:
            df = pd.read_json(uploaded_file)

        if df.empty or len(df.columns) == 0:
            st.warning("Your file has no data.")
            st.stop()

        st.success("Data uploaded successfully!")

        original_df = df.copy()

        # SEARCH
        st.header("🔎 Search Data")

        search = st.text_input(
            "Search across all columns",
            placeholder="Search Harsh, Delhi, IT..."
        )

        if search:
            mask = df.astype(str).apply(
                lambda col: col.str.contains(
                    search,
                    case=False,
                    na=False,
                    regex=False
                )
            ).any(axis=1)

            df = df[mask]

        # ADVANCED MULTI-COLUMN FILTERS
        st.header("🎯 Advanced Filters")

        filter_columns = st.multiselect(
            "Select as many columns as you want to filter",
            options=list(original_df.columns),
            help="You can select multiple columns together."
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
                    df = df[
                        df[col].astype(str).isin(selected_values)
                    ]

        if st.button("🔄 Reset all filters"):
            st.rerun()

        # KPI CARDS
        st.header("📈 Data Summary")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Records", len(original_df))
        c2.metric("Filtered Records", len(df))
        c3.metric("Total Columns", len(original_df.columns))
        c4.metric(
            "Missing Values",
            int(df.isna().sum().sum())
        )

        # COLUMN SELECTION
        st.header("📋 Select Columns")

        selected_columns = st.multiselect(
            "Choose only the columns you want to display",
            options=list(df.columns),
            default=list(df.columns)
        )

        if not selected_columns:
            st.warning("Please select at least one column.")
            st.stop()

        # ROW SELECTION
        st.header("🔢 Select Number of Rows")

        if len(df) > 0:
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
        else:
            st.warning("No records match your filters.")
            st.stop()

        # VISUALIZATION
        st.header("📊 Advanced Data Visualization")

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        all_columns = list(df.columns)

        if numeric_columns:

            chart_type = st.selectbox(
                "Select Graph Type",
                [
                    "Bar Chart",
                    "Line Chart",
                    "Area Chart",
                    "Pie Chart",
                    "Doughnut Chart",
                    "Scatter Plot",
                    "Histogram",
                    "Box Plot",
                    "Violin Plot",
                    "Treemap",
                    "Sunburst",
                    "Heatmap (Correlation)"
                ]
            )

            if chart_type == "Heatmap (Correlation)":

                if len(numeric_columns) >= 2:
                    correlation = df[numeric_columns].corr()

                    fig = px.imshow(
                        correlation,
                        text_auto=".2f",
                        aspect="auto",
                        color_continuous_scale="RdBu_r",
                        title="Correlation Heatmap"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )
                else:
                    st.warning(
                        "Heatmap needs at least two numeric columns."
                    )

            else:
                x_axis = st.selectbox(
                    "Select X Axis / Category",
                    all_columns
                )

                y_axis = st.selectbox(
                    "Select Y Axis / Numeric Value",
                    numeric_columns
                )

                if chart_type == "Histogram":
                    fig = px.histogram(
                        df,
                        x=y_axis,
                        title=f"Distribution of {y_axis}"
                    )

                elif chart_type == "Bar Chart":
                    fig = px.bar(
                        df,
                        x=x_axis,
                        y=y_axis,
                        title=f"{y_axis} by {x_axis}"
                    )

                elif chart_type == "Line Chart":
                    fig = px.line(
                        df,
                        x=x_axis,
                        y=y_axis,
                        title=f"{y_axis} Trend"
                    )

                elif chart_type == "Area Chart":
                    fig = px.area(
                        df,
                        x=x_axis,
                        y=y_axis,
                        title=f"{y_axis} Area Analysis"
                    )

                elif chart_type == "Pie Chart":
                    fig = px.pie(
                        df,
                        names=x_axis,
                        values=y_axis,
                        title="Pie Chart"
                    )

                elif chart_type == "Doughnut Chart":
                    fig = px.pie(
                        df,
                        names=x_axis,
                        values=y_axis,
                        hole=0.5,
                        title="Doughnut Chart"
                    )

                elif chart_type == "Scatter Plot":
                    fig = px.scatter(
                        df,
                        x=x_axis,
                        y=y_axis,
                        title="Scatter Plot"
                    )

                elif chart_type == "Box Plot":
                    fig = px.box(
                        df,
                        x=x_axis,
                        y=y_axis,
                        title="Box Plot"
                    )

                elif chart_type == "Violin Plot":
                    fig = px.violin(
                        df,
                        x=x_axis,
                        y=y_axis,
                        box=True,
                        title="Violin Plot"
                    )

                elif chart_type == "Treemap":
                    fig = px.treemap(
                        df,
                        path=[x_axis],
                        values=y_axis,
                        title="Treemap Analysis"
                    )

                elif chart_type == "Sunburst":
                    fig = px.sunburst(
                        df,
                        path=[x_axis],
                        values=y_axis,
                        title="Sunburst Analysis"
                    )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        else:
            st.info("No numeric columns available for graphs.")

        # DOWNLOAD
        st.header("⬇️ Export Data")

        export_df = df[selected_columns]

        csv_data = export_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "Download All Filtered Rows (CSV)",
            data=csv_data,
            file_name="filtered_data.csv",
            mime="text/csv"
        )

    except Exception as e:
        st.error(f"Error: {e}")

else:
    st.info(
        "Upload your CSV, Excel or JSON file "
        "to start analysing your data."
    )

    st.markdown("""
    ### Dashboard Features

    - Multiple column filtering
    - Numeric range filtering
    - Global search
    - Custom row selection
    - Custom column selection
    - 12 interactive graph types
    - Data export
    """)
