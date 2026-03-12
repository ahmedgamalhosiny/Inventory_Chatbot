from .state import InventoryState
from .prompts import *
from database.database import execute_query, get_schema_description
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, AIMessage

# Initialize the LLM
llm = ChatGroq(model_name='openai/gpt-oss-120b', temperature=0)

def get_messages_with_system(prompt_content, state):
    """
    Combines the core system prompt with node-specific instructions into a 
    single SystemMessage for better coherence, followed by the conversation history.
    """
    combined_system = f"{system_prompt}\n\n{prompt_content}"
    return [SystemMessage(content=combined_system)] + state['messages']



def intent_classifier_node(state: InventoryState) -> dict:
    """Classifies user intent."""
    messages = get_messages_with_system(intent_classifier_prompt, state)
    response = llm.invoke(messages)
    intent = response.content.strip().upper()
    return {"intent": intent}


def chitchat_node(state: InventoryState) -> dict:
    """Handles general conversation."""
    messages = get_messages_with_system(chitchat_prompt, state)
    response = llm.invoke(messages)
    return {"messages": [response]}


def generator_node(state: InventoryState) -> dict:
    """Generates SQL query using the current database schema."""
    schema = get_schema_description()
    formatted_prompt = generator_prompt.format(schema=schema)
    
    messages = get_messages_with_system(formatted_prompt, state)
    response = llm.invoke(messages)
    return {"sql": response.content}


def executer_node(state: InventoryState) -> dict:
    """Executes SQL query against SQLite."""
    sql_text = state.get('sql', "")
    
    # Robust SQL extraction
    clean_sql = sql_text
    if "```sql" in sql_text:
        clean_sql = sql_text.split("```sql")[1].split("```")[0].strip()
    elif "```" in sql_text:
        clean_sql = sql_text.split("```")[1].split("```")[0].strip()
    
    clean_sql = clean_sql.strip().rstrip(';')
    
    print(f">> Executing SQL:\n{clean_sql}")
    result = execute_query(clean_sql)

    if result['success']:
        return {
            "sql_results": str(result['data']),
            "sql_error": None
        }
    else:
        current_errors = state.get('error_count', 0)
        return {
            "sql_error": result['error'],
            "error_count": current_errors + 1
        }


def responder_node(state: InventoryState) -> dict:
    """Converts SQL results into Natural Language."""
    error_count = state.get('error_count', 0)
    max_retries_note = " (Maximum correction attempts reached)" if error_count >= 3 else ""
    
    formatted_prompt = responder_prompt.format(
        sql_results=state.get('sql_results', "No records found."),
        error_message=f"{state.get('sql_error', 'None')}{max_retries_note}"
    )
        
    messages = get_messages_with_system(formatted_prompt, state)
    response = llm.invoke(messages)
    return {"messages": [response]}


def corrector_node(state: InventoryState) -> dict:
    """Fixes failed SQL queries using the schema and error message."""
    schema = get_schema_description()
    formatted_prompt = corrector_prompt.format(
        schema=schema,
        failed_query=state.get('sql', "Unknown"),
        error_message=state.get('sql_error', "Unknown error")
    )
        
    messages = get_messages_with_system(formatted_prompt, state)
    response = llm.invoke(messages)
    return {"sql": response.content}


def out_of_scope_node(state: InventoryState) -> dict:
    """Handles requests outside the inventory scope."""
    messages = get_messages_with_system(out_of_scope_prompt, state)
    response = llm.invoke(messages)
    return {"messages": [response]}
