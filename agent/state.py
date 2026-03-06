from typing import TypedDict, Annotated, Optional
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage



class InventoryState(TypedDict):
    
    # conversation history
    messages: Annotated[list[AnyMessage], add_messages]
    
    # generated SQL query
    current_sql: Optional[str]
    
    # error to self correct
    sql_error: Optional[str]
    
    # if query seccess the rows saved here
    sql_results: Optional[list[dict]]
    
    # oscillation 
    error_count: int
