# app.py
import streamlit as st
import requests
import json

API_URL = "http://127.0.0.1:8000/mcp/tools/run_sql_query"

st.set_page_config(page_title="MCP DB Query Assistant", layout="centered")
st.title("MCP DB Query Assistant")

question = st.text_input("Ask a question about sales data:")

if st.button("Run Query"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Thinking..."):
            try:
                response = requests.post(API_URL, json={"question": question})
                data = response.json()

                if "error" in data:
                    st.error(f"❌ {data['error']}")
                else:
                    st.success("✅ Query executed successfully")

                    # Show generated SQL (if backend includes it)
                    if "query" in data:
                        st.code(data["query"], language="sql")

                    # Show tabular results
                    if "records" in data:
                        st.dataframe(data["records"])
                    elif "result" in data:
                        st.metric("Result", data["result"])
                    else:
                        st.json(data)

            except Exception as e:
                st.error(f"Error calling API: {e}")
