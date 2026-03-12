# Enterprise Inventory Chatbot 

A smart, conversational inventory management assistant powered by LangGraph.

## Tech Behind the Scenes

We built this bot to be super easy to use, whether you're a developer or someone from the sales team. Here’s a quick look at how it works:

### Why LangGraph?
Instead of a simple "prompt-and-answer" setup, we used **LangGraph**. Think of it like a flowchart where the AI can make decisions. 
Because of this "graph" structure, if the AI makes a mistake while trying to get your data, it doesn't just crash. It uses conditional loops to look at the error, fix its own mistake, and try again before talking to you!

### How it understands you
The bot routes your questions into one of **3 specialized paths**:
1. **SQL (Database Query)**: For data requests. The bot writes valid SQLite, executes it, and narrates the results.
2. **CHITCHAT**: For greetings and general questions about its capabilities.
3. **OUT_OF_SCOPE**: For unrelated requests (e.g., "Tell me a joke"). The bot politely declines and guides you back to inventory topics.

### Advanced Features
- **Self-Correction Loop**: If a generated SQL query fails, the bot automatically analyzes the error, fixes the query, and re-executes it (up to 3 attempts).
- **Max Retries Notification**: If the bot reaches its maximum correction attempts without success, it proactively informs you of the technical difficulty and suggests rephrasing, ensuring transparency.
- **Persistent Memory**: Thanks to `MemorySaver`, the bot remembers your previous questions within a session (using `thread_id`).
- **Clean Output**: Interactive terminal output is optimized to show only the data you need without technical noise.

## Project Structure
```text
inventory_chatbot/
├── agent/                  # Core Bot Logic
│   ├── graph.py            # LangGraph workflow & routing
│   ├── nodes.py            # Processing logic for each graph step
│   ├── prompts.py          # AI instructions & personas
│   └── state.py            # Chatbot state definition
├── database/               # Data Layer
│   ├── database.py         # connection handling & query execution
│   ├── schema.py           # Table definitions & setup
│   └── seed_db.py          # Script for populating test data
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
└── .env                    # API configuration
```

## Architecture Diagram
The system follows a modular state-machine design:

![Architecture Diagram](images/graph.PNG)

## Setup & Running Instructions

### 1. Requirements & Dependencies
```bash
pip install -r requirements.txt
```

### 2. Environment Variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_api_key_here
```

### 3. Data Seeding (Optional)
To test the bot with a large, diverse dataset (1000+ records), run:
```bash
python -m database.seed_db
```

### 4. Run the Chatbot
```bash
python main.py
```
