import os
from sqlalchemy import create_engine, text
from crewai import Agent, Task, Crew, LLM
from crewai.tools import tool

# ==============================
# 🔐 SET YOUR CONFIG HERE
# ==============================

os.environ["OPENAI_API_KEY"] = "NA"

DATABASE_URL = "postgresql://postgres:admin@localhost:5432/aswin"

# ==============================
# 🧱 DATABASE CONNECTION
# ==============================

engine = create_engine(DATABASE_URL)

def run_query(sql_query: str):
    try:
        # Basic safety (important)
        if any(word in sql_query.lower() for word in ["drop", "delete", "truncate", "update", "insert"]):
            return "❌ Only SELECT queries are allowed."

        with engine.connect() as connection:
            result = connection.execute(text(sql_query))
            rows = result.fetchall()
            return [dict(row._mapping) for row in rows]
    except Exception as e:
        return f"❌ Error: {str(e)}"


# ==============================
# 🛠 TOOL FOR CREWAI
# ==============================

@tool
def query_database(sql_query: str) -> str:
    """Executes SQL query on the database and returns results."""
    return str(run_query(sql_query))


# ==============================
# 🤖 LLM SETUP
# ==============================

local_llm = LLM(
    model="ollama/llama3:latest"
)
# ==============================
# 🤖 AGENT
# ==============================

db_agent = Agent(
    role="Database Analyst",
    goal="Generate correct SQL and fetch accurate results",
    backstory=(
        "You are a strict SQL expert. "
        "You ALWAYS use JOINs when relationships exist. "
        "You NEVER guess results. "
        "You ALWAYS use the query_database tool to execute queries."
    ),
    tools=[query_database],
    llm=local_llm,
    verbose=True,
    max_iter=5,
    allow_delegation=False
)

# ==============================
# 📚 SCHEMA
# ==============================
SCHEMA = """
Tables:

courses(id, name, description, position, active, created_at, updated_at)

students(id, name, dob, gender, contact_number, active, created_at, updated_at)

courses_students(course_id, student_id)

Relationships:
courses_students.course_id → courses.id
courses_students.student_id → students.id
"""

# ==============================
# 🧩 USER INPUT
# ==============================
question = input("\n💬 Ask your DB question: ")

# ==============================
# 🧩 TASK
# ==============================
task = Task(
    description=f"""
You are working with a PostgreSQL database.

Schema:
{SCHEMA}

Relationships:
- courses_students.course_id → courses.id
- courses_students.student_id → students.id

User Question:
{question}

IMPORTANT LOGIC RULE:

- "Most" means highest COUNT
- "Second most" means SECOND HIGHEST DISTINCT COUNT (not second row)
- If multiple rows have same count, return ALL of them

Instructions:
1. Generate SQL using GROUP BY and COUNT
2. Use DISTINCT ranking logic when needed
3. Use HAVING clause for filtering
4. Execute using query_database tool
5. Return all matching results clearly

DO NOT:
- Assume ordering equals ranking
- Return only one row if multiple match

""",
    agent=db_agent,
    expected_output="Final answer based on DB query"
)

task = Task(
    description=f"""
    You have access to a PostgreSQL database with the following schema:

    {SCHEMA}

    Relationships:
    - courses_students.course_id → courses.id
    - courses_students.student_id → students.id

    User Question:
    {question}

    Instructions:
    1. Convert the question into a SQL query
    2. You MUST use JOIN between tables when needed
    3. Count number of students per course
    4. Use GROUP BY and ORDER BY DESC
    5. Use the query_database tool to execute the query
    6. Return only the final answer (not SQL, not raw data)

    IMPORTANT:
    - Only SELECT queries allowed
    - Do NOT guess — always use the tool
    """,
        agent=db_agent,
        expected_output="Final answer based on DB query"
)

# ==============================
# 🚀 CREW EXECUTION
# ==============================

crew = Crew(
    agents=[db_agent],
    tasks=[task],
    verbose=True
)

if __name__ == "__main__":
    result = crew.kickoff()
    print("\n\n########################")
    print("## FINAL OUTPUT:")
    print("########################\n")
    print(result)