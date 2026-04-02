import os
from crewai import Agent, Task, Crew, LLM

# 1. Set a dummy key just to bypass the strict validation check
# (CrewAI sometimes checks for this string before it even looks at your local config)
os.environ["OPENAI_API_KEY"] = "NA"

# 2. Define the Local LLM using the CrewAI native class
# The "ollama/" prefix is the secret sauce here
local_llm = LLM(
    model="ollama/llama3:latest"
)

# 3. Define your Agents
researcher = Agent(
    role='Senior Researcher',
    goal='Uncover breakthroughs in AI',
    backstory='Expert at finding tech trends.',
    llm=local_llm,
    verbose=True,
    max_execution_time=300,
    max_iter=3,
    allow_delegation=False
)

writer = Agent(
    role='Tech Content Strategist',
    goal='Write a blog post',
    backstory='You simplify complex tech.',
    llm=local_llm,
    verbose=True,
    max_execution_time=300,
    max_iter=3,
    allow_delegation=False
)

# 4. Define Tasks
task1 = Task(
    description="Analyze AI trends of 2026.", 
    agent=researcher, 
    expected_output="A list of 3 trends."
)
task2 = Task(
    description="Summarize the research into a short tweet.", 
    agent=writer, 
    expected_output="A tweet under 280 characters."
)

# 5. Create and Start the Crew
crew = Crew(
    agents=[researcher, writer],
    tasks=[task1, task2],
    verbose=True
)

result = crew.kickoff() # In latest CrewAI, use kickoff() instead of start()
print("\n\n########################")
print("## FINAL OUTPUT:")
print("########################\n")
print(result)