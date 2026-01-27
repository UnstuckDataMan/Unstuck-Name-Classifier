import io
import pandas as pd
import streamlit as st
from classifier import classify_first_name
#Gender Classifier from Name
st.set_page_config(page_title="Name→Gender Classifier", page_icon="👤", layout="centered")
st.title("👤 Name → Gender Classifier")

st.write("Upload a CSV or Excel, pick the first-name column, and download with an added m/f/unknown column.")

file = st.file_uploader("Upload file", type=["csv","xls","xlsx"])
new_col = st.text_input("Output column name", value="gender_mf")

if file:
    if file.name.lower().endswith((".xls",".xlsx")):
        df = pd.read_excel(file)
        filetype = "excel"
    else:
        df = pd.read_csv(file)
        filetype = "csv"

    col = st.selectbox("Select the first-name column", options=df.columns.tolist())

    if st.button("Classify"):
        df[new_col] = [classify_first_name(v) for v in df[col]]
        df.reset_index(drop=True, inplace=True)  # keep clean 0..N order in preview

        st.success("Done! Preview below.")
        st.dataframe(df.head(20), use_container_width=True)

        if filetype == "excel":
            buf = io.BytesIO()
            with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                df.to_excel(writer, index=False)
            st.download_button("Download Excel", data=buf.getvalue(), file_name="classified.xlsx")
        else:
            csv_bytes = df.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", data=csv_bytes, file_name="classified.csv")
