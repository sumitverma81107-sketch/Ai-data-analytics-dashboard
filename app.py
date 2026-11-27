
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="AI Data Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Data Analytics Dashboard")
st.caption("Upload, analyse, filter and visualize your data")

uploaded_file = st.file_uploader(
    "Upload your data",
    type=["csv", "xlsx", "json"]
)

if uploaded_file:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(".xlsx"):
            df = pd.read_excel(uploaded_file)
        else:
            df = pd.read_json(uploaded_file)

        st.success("Data uploaded successfully!")

        st.subheader("Search your data")
        search = st.text_input("Search anything")

        if search:
            mask = df.astype(str).apply(
                lambda col: col.str.contains(
                    search, case=False, na=False
                )
            ).any(axis=1)
            df = df[mask]

        st.subheader("Filters")

        filter_column = st.selectbox(
            "Select column to filter",
            ["None"] + list(df.columns)
        )

        if filter_column != "None":
            values = df[filter_column].dropna().unique()
            selected = st.multiselect(
                "Select values",
                values
            )
            if selected:
                df = df[df[filter_column].isin(selected)]

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Records", len(df))
        c2.metric("Total Columns", len(df.columns))
        c3.metric("Missing Values", int(df.isna().sum().sum()))

        st.subheader("Data Preview")
        st.dataframe(df, use_container_width=True)

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:
            st.subheader("Data Visualization")

            x_axis = st.selectbox(
                "Select category / X axis",
                df.columns
            )

            y_axis = st.selectbox(
                "Select values / Y axis",
                numeric_columns
            )

            chart_type = st.selectbox(
                "Choose graph",
                ["Bar", "Line", "Pie", "Scatter", "Histogram"]
            )

            if chart_type == "Bar":
                fig = px.bar(df, x=x_axis, y=y_axis)
            elif chart_type == "Line":
                fig = px.line(df, x=x_axis, y=y_axis)
            elif chart_type == "Pie":
                fig = px.pie(df, names=x_axis, values=y_axis)
            elif chart_type == "Scatter":
                fig = px.scatter(df, x=x_axis, y=y_axis)
            else:
                fig = px.histogram(df, x=y_axis)

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Download Filtered Data")

        st.download_button(
            "Download CSV",
            df.to_csv(index=False).encode("utf-8"),
            "filtered_data.csv",
            "text/csv"
        )

    except Exception as e:
        st.error(f"Error reading data: {e}")

else:
    st.info("Please upload a CSV, Excel or JSON file to start.")
