from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from agent.state import InventoryState
from agent.nodes import llm_node, execute_sql_node, oscillation_node


def route_from_llm(state: InventoryState) -> str:
    """
    Decides where to go after the LLM respond.
    """
    last_message = state["messages"][-1].content
    
    # If SQL tags hit the database.
    if "```sql" in last_message:
        return "execute_sql"
    
    # Path 2, 3, or final DB answer -> done.
    return "end"


def route_from_db(state: InventoryState) -> str:
    """
    Decides where to go after the Database returns.
    OSCILLATION logic 
    """
    if state.get("error_count", 0) >= 3:
        print("OSCILLATION DETECTED! Routing to safe fail.")
        return "oscillation"
        
    # success or error always loop back to the LLM.
    return "llm"



# GRAPH

builder = StateGraph(InventoryState)

builder.add_node("llm", llm_node)
builder.add_node("execute_sql", execute_sql_node)
builder.add_node("oscillation", oscillation_node)

builder.add_edge(START, "llm")


builder.add_conditional_edges(
    "llm",
    route_from_llm, 
    {
    "execute_sql": "execute_sql",
    "end": END
})


builder.add_conditional_edges("execute_sql", route_from_db, {
    "oscillation": "oscillation",
    "llm": "llm"
})


builder.add_edge("oscillation", END)


memory = MemorySaver()
app = builder.compile(checkpointer=memory)

