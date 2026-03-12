from typing import Annotated, Optional, TypedDict, List 
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class InventoryState(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]
    intent: str
    sql: Optional[str]
    sql_results: Optional[str]
    sql_error: Optional[str]
    error_count: int
