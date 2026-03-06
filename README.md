# Enterprise Inventory Chatbot 

A smart, conversational inventory managing assistant.

## Tech Behind the Scenes

We built this bot to be super easy to use, whether you're a developer or someone from the sales team. Here’s a quick look at how it works:

### Why LangGraph?
Instead of a simple "prompt-and-answer" setup, we used **LangGraph**. Think of it like a flowchart where the AI can make decisions. 
Because of this "graph" structure, if the AI makes a mistake while trying to get your data, it doesn't just crash. It uses conditional loops to look at the error, fix its own mistake, and try again before talking to you!

### How it understands you
The bot routes your questions into one of **3 expected paths**:
1. **Fetching Data**: You ask for inventory stats. The bot writes a database query, grabs the info, and reads it back to you in plain English.
2. **Keeping it Safe**: You ask for something it shouldn't access (like employee salaries). The bot politely says no and reminds you what it *can* do.
3. **Just Chatting**: You say "hello" or "thanks". The bot skips the database entirely and just chats back.

### The Database
We used **SQLite**. It’s lightweight, incredibly fast, and lives right inside a single file (`inventory.db`). This makes it beautifully simple to set up and test without needing to install heavy database servers!

## Architecture Diagram
The following diagram illustrates the system design and data flow for the Inventory Chatbot (SQL):

![Architecture Diagram](graph.PNG)

## Setup & Running Instructions

### 1. Requirements & Dependencies
Before running the project, ensure you have Python installed and install the required dependencies:
```bash
pip install -r requirements.txt
```

### 2. Environment Variables
You need to set up your environment variables. Create a `.env` file in the root directory and add your Groq API key:
```env
GROQ_API_KEY=your_api_key_here
```

### 3. Run the Chatbot
To start the terminal-based conversational agent, run the following command in your terminal from the root directory:
```bash
python main.py
```
