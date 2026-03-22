import os

from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)
import sqlite3
from typing import Annotated, TypedDict, Literal
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
from tavily import TavilyClient

# ==========================================
# 1. DATABASE SETUP & TOOL
# ==========================================
def setup_database():
    """Initializes the SQLite database with the required schema."""
    conn = sqlite3.connect("jobmatch.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            score INTEGER,
            strengths TEXT,
            gaps TEXT,
            web_url TEXT,
            evaluation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

setup_database()

@tool
def db_tool(action: str, candidate: str = None, score: int = None, strengths: str = None, gaps: str = None, web_url: str = None, limit: int = 3) -> str:
    """Saves candidate data to SQLite (INSERT) and retrieves it (SELECT, LIST, TOP, DELETE).
    Actions supported: 'INSERT', 'SELECT', 'LIST', 'TOP', 'DELETE'.
    """
    conn = sqlite3.connect("jobmatch.db")
    cursor = conn.cursor()
    
    try:
        if action == "INSERT":
            cursor.execute("INSERT OR REPLACE INTO candidates (name, score, strengths, gaps, web_url) VALUES (?, ?, ?, ?, ?)",
                           (candidate, score, strengths, gaps, web_url))
            conn.commit()
            return f"Saved successfully. Record inserted for {candidate}."
            
        elif action == "SELECT":
            cursor.execute("SELECT * FROM candidates WHERE name = ?", (candidate,))
            row = cursor.fetchone()
            if not row: return f"No record found for {candidate}."
            return f"Record retrieved: {row}"
            
        elif action == "LIST":
            cursor.execute("SELECT name, score, evaluation_date FROM candidates")
            rows = cursor.fetchall()
            if not rows: return "No candidates in the database yet"
            return f"Candidates: {rows}"
            
        elif action == "TOP":
            cursor.execute("SELECT name, score FROM candidates ORDER BY score DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return f"Top {limit} candidates: {rows}"
            
        elif action == "DELETE":
            cursor.execute("DELETE FROM candidates WHERE name = ?", (candidate,))
            if cursor.rowcount == 0:
                conn.commit()
                return "No record found for that candidate"
            conn.commit()
            return f"Successfully deleted {candidate}."
        else:
            return "Invalid action."
    finally:
        conn.close()

# ==========================================
# 2. EXTRA FUNCTION (ADD HERE)
# ==========================================

def view_all_candidates():
    conn = sqlite3.connect("jobmatch.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM candidates")
    rows = cursor.fetchall()

    for row in rows:
        print(row)

    conn.close()

# ==========================================
# 3. WEB SEARCH TOOL
# ==========================================
@tool
def web_search(query: str) -> str:
    """Search the web for a candidate's LinkedIn, GitHub, or portfolio."""
    try:
        tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
        response = tavily.search(query=query, search_depth="basic")
        results = [f"{res['url']} - {res['content']}" for res in response['results']]
        if not results:
            return "No online profile found."
        return "\n".join(results)
    except Exception as e:
        return "No online profile found."

# ==========================================
# 4. LLM JD SCORER TOOL
# ==========================================
@tool
def jd_scorer(candidate_name: str, profile_summary: str, job_description: str) -> str:
    """Score a candidate 0-100 against the Job Description with strengths and gaps."""
    scorer_llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash-latest",
    temperature=0
)
    
    prompt = f"""
    Evaluate candidate '{candidate_name}' against this job description/role: '{job_description}'.
    Candidate's background/context: '{profile_summary}'
    
    CRITICAL EDGE CASES TO ENFORCE:
    1. If the background says 'No online profile found' BUT skills are mentioned in the command context, base the score on those skills (typically 60-80). 
    2. If there's no online profile AND no specific skills mentioned, score them 40-55 and set Decision to "Insufficient Info - Request Resume". DO NOT reject them or give a 0.
    3. If the candidate is clearly in the wrong field (e.g., baker applying for Python dev), score below 30 and set Decision to "Reject".
    
    Return exactly in this format:
    Score: [Score]/100
    Strengths: [Comma separated list]
    Gaps: [Comma separated list]
    Decision: [Decision]
    """
    return scorer_llm.invoke(prompt).content

# ==========================================
# 5. AGENTIC WORKFLOW (LANGGRAPH)
# ==========================================
# Define State
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

# Setup LLM and Bind Tools
tools =[web_search, jd_scorer, db_tool]
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash-latest",
    temperature=0.2
)
llm_with_tools = llm.bind_tools(tools)

# System Prompt explicitly defining ReAct and Tool flow
SYSTEM_PROMPT = """You are JobMatch AI, an autonomous Resume Screening Agent. 
You MUST reason step-by-step using the ReAct framework.
Before making a tool call, output your thought process starting exactly with: 'Thought: [your reasoning]'.

When asked to evaluate a candidate, you MUST autonomously complete this exact flow:
1. web_search: Find their background.
2. jd_scorer: Score them against the role.
3. db_tool: INSERT their data (name, score, strengths, gaps, web_url).
4. db_tool: SELECT to verify the record was saved correctly.
5. Final Answer: Summarize the result to the recruiter.

If evaluating a candidate with no online profile, DO NOT reject them immediately. Still run jd_scorer using the skills mentioned in the prompt.
"""

def agent_node(state: AgentState):
    """The thinking node - runs the LLM"""
    messages = state["messages"]
    # Inject system prompt at the beginning if not present
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
        
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def should_continue(state: AgentState) -> Literal["tools", "hard_stop", "__end__"]:
    """Conditional Edge router to handle standard tool calls and the 8-iteration hard stop limit."""
    messages = state["messages"]
    last_message = messages[-1]
    
    # Calculate tool loops (1 loop = AI message with tool call + ToolMessage observation)
    tool_calls_count = len([m for m in messages if isinstance(m, ToolMessage)])
    
    # Edge case: Max loop count (stop after 8 iterations)
    if tool_calls_count >= 8:
        return "hard_stop"

    if not last_message.tool_calls:
        return "__end__"
        
    return "tools"

def hard_stop_node(state: AgentState):
    """Handles the requirement to hard stop after 8 iterations and write a final answer."""
    final_msg = AIMessage(content="FINAL ANSWER: Agent exceeded 8 iterations limit. Hard stop. Returning data collected so far. Please review database for partial saves.")
    return {"messages":[final_msg]}

# Build the Graph
workflow = StateGraph(AgentState)
workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(tools))
workflow.add_node("hard_stop", hard_stop_node)

workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue)
workflow.add_edge("tools", "agent")
workflow.add_edge("hard_stop", END)

app = workflow.compile()

# ==========================================
# 6. EXECUTION & REACT TRACE PRINTER
# ==========================================
def run_command(command: str):
    print(f"\n{'='*50}\nCommand: '{command}'\n{'-'*50}")
    
    events = app.stream({"messages":[HumanMessage(content=command)]}, stream_mode="values")
    
    # Custom logger to print exact ReAct Trace (Thought -> Action -> Observation)
    for event in events:
        last_msg = event["messages"][-1]
        
        if isinstance(last_msg, AIMessage):
            # Print Thought
            if last_msg.content and "Thought:" in last_msg.content:
                print(f"{last_msg.content}")
            elif last_msg.content:
                print(f"Thought: {last_msg.content}")
                
            # Print Action
            if last_msg.tool_calls:
                for tc in last_msg.tool_calls:
                    print(f"Action: {tc['name']}({tc['args']})")
                    
        elif isinstance(last_msg, ToolMessage):
            # Print Observation
            # Truncate long observations for cleaner terminal output
            obs = last_msg.content[:200] + "..." if len(last_msg.content) > 200 else last_msg.content
            print(f"Observation: {obs}\n")
def view_all_candidates():
    conn = sqlite3.connect("jobmatch.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM candidates")
    rows = cursor.fetchall()

    if not rows:
        print("❌ No data found in database")
    else:
        for row in rows:
            print(row)

    conn.close()

# if __name__ == "__main__":
#     # Test 1: Happy Path
#     run_command("Score Rahul Sharma for our Python backend role, search his GitHub, save results, and recommend.")
    
#     # Test 2: Edge Case - Candidate with no online presence but has skills
#     run_command("Evaluate Priya Mehta for our Python backend role. She knows FastAPI and PostgreSQL, save results.")
    
#     # Test 3: Edge Case - Wrong Field
#     run_command("Score John Doe, a professional Baker, for our Cloud DevOps role. Save results.")
    
#     # Test 4: Edge Case - Database Queries
#     run_command("Show all evaluated candidates.")

if __name__ == "__main__":
    run_command("Score Rahul Sharma for our Python backend role...")
    run_command("Evaluate Priya Mehta for our Python backend role...")
    run_command("Score John Doe, a professional Baker...")

    print("\n📊 DATABASE CONTENT:")
    view_all_candidates()