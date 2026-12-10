from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from supabase_client import supabase
import os
import requests
import json
import traceback
from dotenv import load_dotenv
import sqlglot
from sqlglot import exp

load_dotenv()

app = FastAPI(title="MCP DB Query Tool")

# Hugging Face API details
HUGGINGFACE_API_URL = "https://router.huggingface.co/v1/chat/completions"
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

# SQL Validation Config
ALLOWED_TABLES = {"sales"}
FORBIDDEN_EXPRESSIONS = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Alter,
    exp.Create,
    exp.Command,
    exp.Grant,
)


class SQLValidationError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


# ------------------------------------------------------------
# Helper: Validate & sanitize LLM-generated SQL via AST
# ------------------------------------------------------------
def validate_and_sanitize_sql(raw_sql: str, max_rows: int = 100) -> str:
    try:
        statements = sqlglot.parse(raw_sql, read="postgres")
    except sqlglot.errors.ParseError as e:
        raise SQLValidationError(f"Invalid SQL syntax: {e}", status_code=400)

    statements = [s for s in statements if s is not None]
    if len(statements) != 1:
        raise SQLValidationError("Only a single SQL statement is allowed.", status_code=400)

    ast = statements[0]

    # 1. Root statement must be a SELECT or UNION
    if not isinstance(ast, (exp.Select, exp.Union)):
        raise SQLValidationError("Only SELECT queries are permitted.", status_code=400)

    # 2. Walk entire AST to block nested writes/DDL (e.g., writable CTEs)
    for node in ast.walk():
        if isinstance(node, FORBIDDEN_EXPRESSIONS):
            raise SQLValidationError("Write or DDL operations are forbidden.", status_code=400)

    # 3. Enforce table allowlist (excluding CTE aliases defined in the query)
    cte_names = {cte.alias_or_name.lower() for cte in ast.find_all(exp.CTE)}
    referenced_tables = {
        table.name.lower() for table in ast.find_all(exp.Table) if table.name
    } - cte_names

    unauthorized = referenced_tables - ALLOWED_TABLES
    if unauthorized:
        raise SQLValidationError(
            f"Access to table(s) not allowed: {', '.join(sorted(unauthorized))}",
            status_code=403,
        )

    # 4. Enforce a default row limit if none was provided
    if isinstance(ast, exp.Select) and not ast.args.get("limit"):
        ast = ast.limit(max_rows)

    return ast.sql(dialect="postgres")


# ------------------------------------------------------------
# Helper: Convert natural language question -> SQL query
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
        "messages": [{"role": "user", "content": prompt}],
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
        question = (body.get("question") or "").strip()
        if not question:
            return JSONResponse({"error": "Question cannot be empty."}, status_code=400)

        # Step 1: Generate SQL
        raw_sql = get_sql_from_question(question)
        print(f"Generated SQL:\n{raw_sql}")

        # Step 2: Validate & sanitize SQL via AST
        safe_sql = validate_and_sanitize_sql(raw_sql)
        print(f"Validated SQL:\n{safe_sql}")

        # Step 3: Execute SQL via hardened Supabase RPC
        response = supabase.rpc("execute_raw_sql", {"query": safe_sql}).execute()
        data = response.data
        if isinstance(data, str):
            data = json.loads(data)

        # Forward database/RPC errors (e.g., timeout or read-only violation)
        if isinstance(data, dict) and "error" in data:
            return JSONResponse(
                {"error": f"Database error: {data['error']}", "query": safe_sql},
                status_code=400,
            )

        # Handle scalar result
        if isinstance(data, (int, float, str)):
            return JSONResponse({"query": safe_sql, "result": data})

        # Handle list of records
        if isinstance(data, list):
            return JSONResponse({"query": safe_sql, "records": data, "count": len(data)})

        # Fallback
        return JSONResponse({"query": safe_sql, "data": data})

    except SQLValidationError as e:
        return JSONResponse({"error": f"Blocked unsafe query: {str(e)}"}, status_code=e.status_code)

    except Exception as e:
        print(traceback.format_exc())
        return JSONResponse({"error": f"Error querying database: {str(e)}"}, status_code=500)
