# # main.py oder agents.py
# from crewai import Agent
# from langchain_anthropic import ChatAnthropic

# # Claude als LLM für den Agent
# claude_llm = ChatAnthropic(
#     model="claude-3-5-sonnet-20241022",   # oder "claude-3-opus-..." für maximale Power
#     temperature=0.7,
#     anthropic_api_key="${ANTHROPIC_API_KEY}"  # liest aus .env
# )

# researcher = Agent(
#     role="Senior Researcher",
#     goal="Finde aktuelle und präzise Informationen",
#     backstory="Du bist ein pedantischer Forscher mit Liebe zum Detail.",
#     tools=[your_search_tool],
#     llm=claude_llm,           # ← hier wird Claude verwendet
#     verbose=True
# )

# #Alternativ kannst du auch global für die ganze Crew setzen:
# from crewai import Crew

# crew = Crew(
#     agents=[researcher, writer],
#     tasks=[research_task, write_task],
#     verbose=2,
#     llm=claude_llm   # ← Alle Agents nutzen automatisch Claude
# )