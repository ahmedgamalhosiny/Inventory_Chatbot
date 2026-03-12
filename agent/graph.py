from .nodes import *
from .state import InventoryState
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver


workflow = StateGraph(InventoryState)


workflow.add_node("intent_classifier", intent_classifier_node)
workflow.add_node("chitchat", chitchat_node)
workflow.add_node("out_of_scope", out_of_scope_node)
workflow.add_node("generator", generator_node)
workflow.add_node("executer", executer_node)
workflow.add_node("corrector", corrector_node)
workflow.add_node("responder", responder_node)



def route_after_classifier(state: InventoryState):
    intent = state.get("intent", "").upper()
    if "SQL" in intent:
        return "generator"
    if "CHITCHAT" in intent:
        return "chitchat"
    return "out_of_scope"
    

def route_after_execution(state: InventoryState):
    if state.get("sql_error") is None:
        return "responder"
    

    if state.get("error_count", 0) >= 3:
        print("!! Max correction attempts reached. Stopping !!")
        return "responder"
        
    return "corrector"



workflow.set_entry_point("intent_classifier")


workflow.add_conditional_edges(
    "intent_classifier",
    route_after_classifier,
    {
        "generator": "generator",
        "chitchat": "chitchat",
        "out_of_scope": "out_of_scope"
    }
)


workflow.add_conditional_edges(
    "executer",
    route_after_execution,
    {
        "responder": "responder",
        "corrector": "corrector"
    }
)



workflow.add_edge("chitchat", END)
workflow.add_edge("out_of_scope", END)
workflow.add_edge("generator", "executer")
workflow.add_edge("corrector", "generator") # The loop back!
workflow.add_edge("responder", END)


app = workflow.compile(checkpointer=MemorySaver())