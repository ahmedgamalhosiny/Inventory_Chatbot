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
    
    # session id so the system keep separaet memory fro each conversation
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
            
            
            final_response = None
            sql_used = None
            

            config = {"configurable": {"thread_id": thread_id}}
            
            for event in app.stream(inputs, config, stream_mode="values"):

                messages = event.get("messages", [])
                if messages:
                    latest_msg = messages[-1]
                    

                    if "```sql" in latest_msg.content:
                        sql_used = latest_msg.content
                        print(">> Agent decided to query the database")


                    elif latest_msg.type == "ai":
                        final_response = latest_msg.content
            

            print("--------------------------------------------------")
            if sql_used:
                print(f"\nSQL Used:\n{sql_used}\n")
                
            print(f"Chatbot: {final_response}")
            print("--------------------------------------------------\n")
            
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}\n")

if __name__ == "__main__":

    main()
