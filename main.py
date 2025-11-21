from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from supabase_client import supabase
import os
import requests
import json
import traceback
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="MCP DB Query Tool")

# Hugging Face API details
HUGGINGFACE_API_URL = "https://router.huggingface.co/v1/chat/completions"
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

# ------------------------------------------------------------
# Helper: Convert natural language question → SQL query
# ------------------------------------------------------------
def get_sql_from_question(question: str) -> str:
    prompt = f"""
You are an expert SQL generator. 
Given this user's question, write a PostgreSQL SELECT query for a table named 'sales' 
with the following columns:
(id, region, product, price, quantity, date, customer, salesperson).
Return only the SQL query — no explanation, no markdown.
Question: {question}
SQL:
"""

    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
    payload = {
        "model": "meta-llama/Llama-3.1-8B-Instruct:sambanova",
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(HUGGINGFACE_API_URL, headers=headers, json=payload)
    result = response.json()

    try:
        sql_text = result["choices"][0]["message"]["content"].strip()
    except Exception:
        raise ValueError(f"Unexpected Hugging Face output: {result}")

    sql = sql_text.replace("```sql", "").replace("```", "").strip()
    return sql


# ------------------------------------------------------------
# MCP Tool Endpoint: /mcp/tools/run_sql_query
# ------------------------------------------------------------
@app.post("/mcp/tools/run_sql_query")
async def run_sql_query(request: Request):
    try:
        body = await request.json()
        question = body.get("question")

        # Step 1: Generate SQL
        sql_query = get_sql_from_question(question)
        print(f"🧠 Generated SQL:\n{sql_query}")

        # Step 2: Execute SQL via Supabase RPC or direct method
        response = supabase.rpc("execute_raw_sql", {"query": sql_query}).execute()
        data = response.data
        if isinstance(data, str):
            data = json.loads(data)

        # ✅ Handle scalar result (e.g. single number)
        if isinstance(data, (int, float, str)):
            return JSONResponse({"query": sql_query, "result": data})

        # ✅ Handle list of records
        if isinstance(data, list):
            return JSONResponse({"query": sql_query, "records": data, "count": len(data)})

        # ✅ Fallback for any other type
        return JSONResponse({"query": sql_query, "data": data})

    except Exception as e:
        print(traceback.format_exc())
        return JSONResponse({"error": f"Error querying database: {str(e)}"}, status_code=500)