import os
import uuid
from dotenv import load_dotenv

load_dotenv() 

from langchain_core.messages import HumanMessage
from agent.graph import app
from database.schema import setup_db


def main():
    print("==================================================")
    print("Welcome to the Enterprise Inventory Chatbot!")
    print("==================================================")
    print("Setting up local SQLite Database...")
    
    # make sure DB exists
    setup_db()
    
    print("\nI'm ready! Ask me anything about your inventory.")
    print("Type 'exit' or 'quit' to close the program.")
    print("--------------------------------------------------\n")
    
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    while True:
        try:
            user_input = input("You: ")
            
            if user_input.lower() in ["quit", "exit", "q"]:
                print("Goodbye!")
                break
            
            if not user_input.strip():
                continue


            inputs = {"messages": [HumanMessage(content=user_input)]}
            print("\nThinking...")
            
            final_state = None
            for event in app.stream(inputs, config, stream_mode="updates"):
                # Track the updates to see what's happening internally if you want
                # But for the user, we just wait until the end or check specific nodes
                final_state = event 
                
                # Proactively print when we see SQL being generated
                for node_name, state_update in event.items():
                    if "sql" in state_update and state_update["sql"]:
                        # Extract raw SQL for logging
                        raw_sql = state_update["sql"]
                        if "```sql" in raw_sql:
                            raw_sql = raw_sql.split("```sql")[1].split("```")[0].strip()
                        print(f">> Agent generated SQL query")

            # After the graph finishes, we get the final state
            # Note: app.stream returns updates, to get final state we can use app.get_state
            state_snapshot = app.get_state(config)
            messages = state_snapshot.values.get("messages", [])
            
            print("--------------------------------------------------")
            if messages:
                latest_msg = messages[-1]
                if latest_msg.type == "ai":
                    print(f"Chatbot: {latest_msg.content}")
            
            print("--------------------------------------------------\n")
            
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}\n")

if __name__ == "__main__":

    main()
