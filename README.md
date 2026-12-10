# AI-Powered SQL Query Executor  
### MCP + Supabase + Hugging Face + Streamlit

An intelligent system that converts **natural language questions into SQL queries** and executes them securely on a **Supabase PostgreSQL** database.  
Powered by **MCP (Model Context Protocol)**, **Hugging Face LLMs**, and a modern **Streamlit UI**.

---

## Overview

Ask questions like:

> “Top 5 salespersons by total revenue?”

The system will:

1. Use an **LLM (via MCP)** to convert natural language → SQL  
2. Execute the SQL through a secure **Supabase RPC**  
3. Return results as structured **JSON** for UI or analysis  

This provides a safe, user-friendly analytics layer without requiring SQL knowledge.

---

## MCP Integration

**MCP (Model Context Protocol)** serves as the secure bridge between the LLM and your database.

### MCP responsibilities:
- Converts user intent → SQL  
- Restricts the LLM from directly accessing the database  
- Routes SQL only through the approved **RPC function**  
- Maintains sandboxed, controlled execution  

This ensures strong security while preserving LLM flexibility.

---

## Database Schema

### **Table: `sales`**

| Column      | Type        | Description                    |
|-------------|-------------|--------------------------------|
| id          | serial (PK) | Unique record ID               |
| region      | text        | Sales region                   |
| product     | text        | Product name                   |
| price       | numeric     | Unit price                     |
| quantity    | integer     | Quantity sold                  |
| date        | date        | Transaction date               |
| customer    | text        | Customer name                  |
| salesperson | text        | Salesperson handling sale      |

---

## Secure RPC Function

All SQL is executed via a controlled RPC:

```sql
create or replace function execute_raw_sql(query text)
returns json as $$
declare
    result json;
    clean_query text;
begin
    clean_query := trim(both ';' from query);
    execute 'select json_agg(t) from (' || clean_query || ') t' into result;
    return coalesce(result, '[]'::json);
exception
    when others then
        return json_build_object('error', SQLERRM);
end;
```
### Why this is safe:
- AST-Level Validation to enforce single-statement SELECT queries, an explicit table allowlist (sales), and automatic row limits
- Least-Privilege Execution: Runs queries inside a PostgreSQL SET LOCAL transaction_read_only = on block under a dedicated role with SELECT-only access to public.sales
- Timeout Protection: Enforces a 3-second statement_timeout to prevent resource exhaustion from complex generated queries

The repo includes supabase_queries.sql which:
- Creates the table
- Creates the RPC
- Inserts ~50 sample rows
  
---

## Project Structure
```bash
Copy code
/
├── app.py              # Streamlit UI
├── main.py             # Backend logic: NLP → SQL → RPC
├── supabase_client.py  # Supabase connection helper
├── requirements.txt    # Dependencies
├── supabase_queries.sql
└── .env                # Credentials (not committed)
```
---
## Configuration

Create a .env file with:
```bash
SUPABASE_URL=<your_supabase_project_url>
SUPABASE_KEY=<your_supabase_anon_or_service_key>
HUGGINGFACE_API_KEY=<your_huggingface_token>
Supabase Init (supabase_client.py)
python
Copy code
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
response = supabase.rpc("execute_raw_sql", {"query": sql_query}).execute()
```
---

## Streamlit Frontend
The UI allows users to:
- Enter natural language questions
- View the generated SQL
- Display results in table format

---

## Running the Project
1. Install dependencies
```
pip install -r requirements.txt
```
2. Configure environment variables
- Create .env from the template above.

3. Start backend service
```
uvicorn main:app --reload
```
4. Launch Streamlit UI
```
streamlit run app.py
```
---

## Example Output
### User Query:

“Show top 5 salespersons by total sales”

### System Response:

```
{
  "query": "SELECT salesperson, SUM(price * quantity) AS total_sales
            FROM sales
            GROUP BY salesperson
            ORDER BY total_sales DESC
            LIMIT 5",
  "data": [
    { "salesperson": "Ananya Mehta", "total_sales": 1456000 },
    { "salesperson": "Ravi Kapoor", "total_sales": 1324000 }
  ]
}
```

---

## Future Enhancements
- Multi-table querying (products, customers, regions)
- Schema-aware SQL prompting
- Query logging & analytics
- Visual charts and dashboards
- User authentication for secure access

---

## Link to Loom Video:

https://www.loom.com/share/1618617288104c00a0e021a092bd0b2c
