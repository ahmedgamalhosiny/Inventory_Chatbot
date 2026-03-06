import json
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_groq import ChatGroq

from agent.state import InventoryState
from agent.prompts import build_system_prompt
from database.database import execute_query, get_schema_description


llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0)

def llm_node(state: InventoryState):
    """
    The Brain and Central Router.
    It looks at the conversation history, any SQL errors, or any SQL results,
    and decides what to do next.
    """
    
    schema = get_schema_description()
    system_prompt = build_system_prompt(schema)
    
    messages = state.get("messages", [])
    sql_error = state.get("sql_error", None)
    sql_results = state.get("sql_results", None)
    
    # inject context if we are looping back from DB
    context_message = ""
    if sql_error:
        context_message += f"\nDATABASE ERROR FROM YOUR LAST QUERY: {sql_error}\nPlease fix your SQL and try again."
    elif sql_results is not None:
        context_message += f"\nDATABASE RESULTS: {json.dumps(sql_results)}\nPlease formulate a conversational answer for the user."


    if context_message:
        messages_to_send = [SystemMessage(content=system_prompt)] + messages + [HumanMessage(content=context_message)]
    else:
        messages_to_send = [SystemMessage(content=system_prompt)] + messages
        

    response = llm.invoke(messages_to_send)
    

    # clean the response from [CHAT] if existed (ex: out of context)
    if response.content.startswith("[CHAT]"):
         cleaned_msg = response.content.replace("[CHAT]", "").strip()
         return {"messages": [AIMessage(content=cleaned_msg)]}

         
    return {"messages": [response]}




def execute_sql_node(state: InventoryState):
    """
    The Database Execution.
    It extracts the SQL from the LLM's message, runs it, and updates the State.
    """

    last_message = state["messages"][-1].content
    
    # extract SQL string between the ```sql ``` 
    if "```sql" in last_message:
        try:
            sql_query = last_message.split("```sql")[1].split("```")[0].strip()
        except IndexError:
            return {"sql_error": "Syntax Error formatting markdown tags. Please wrap query in ```sql and ```"}
    else:
        return {"sql_error": "No SQL found in output. Please wrap query in ```sql and ```."}
        
    print(f"\\n[DB NODE] Executing: {sql_query}\\n")
    
    # hit the DB
    result = execute_query(sql_query)
    
    if result["success"]:
        return {
            "current_sql": sql_query,
            "sql_results": result["data"],
            "sql_error": None, # clean the error state 
            "error_count": 0   # reset oscillation counter
        }

    else:
        # record error and increment counter
        current_errors = state.get("error_count", 0)

        return {
            "current_sql": sql_query,
            "sql_error": result["error"],
            "error_count": current_errors + 1
        }
        

def oscillation_node(state: InventoryState):
    """
    Safe Fail.
    If the LLM can't write valid SQL after 3 tries, we stop the loop and tell the user.
    """
    failure_msg = "I'm having trouble querying the database for that information right now. Could you please rephrase your request? Perhaps it doesn't align with my current records."
    
    return {
        "messages": [AIMessage(content=failure_msg)]
    }
