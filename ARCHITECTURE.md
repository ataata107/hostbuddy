# 🏗️ Agentic Merchant Chatbot Architecture

## 📁 Project Structure

```
HostBuddy/
├── main.py                    # CLI interface for the agentic chatbot
├── web_app.py                 # Web interface for the agentic chatbot
├── chatbot.py                 # LangChain agent implementation
├── agent_tools.py             # LangChain tools for catalog operations
├── merchant_integrations.py   # Square/PayPal API integrations
├── config.py                  # Configuration management
├── requirements.txt           # Python dependencies
├── env_example.txt           # Environment variables template
├── README.md                 # Project documentation
├── .gitignore               # Git ignore rules
└── templates/               # Web interface templates
    └── index.html           # Main web interface template
```

## 🤖 Agentic Architecture

### **Core Components:**

1. **LangChain Agent** (`chatbot.py`)
   - Uses OpenAI GPT-3.5-turbo as the reasoning engine
   - Manages conversation history and context
   - Orchestrates tool selection and execution

2. **Specialized Tools** (`agent_tools.py`)
   - `search_catalog`: Search for specific items
   - `list_catalog`: Get all available items
   - `get_item_price`: Get price of specific items
   - `get_catalog_stats`: Get catalog statistics

3. **Merchant Integrations** (`merchant_integrations.py`)
   - Square API integration with OAuth
   - PayPal API integration with OAuth
   - Abstract base class for extensibility

4. **Configuration** (`config.py`)
   - Environment variable management
   - Configuration validation
   - Multi-merchant support

### **Agent Flow:**

```
User Query → LangChain Agent → Tool Selection → Tool Execution → Response Generation
```

1. **User Input**: Natural language query
2. **Agent Reasoning**: GPT analyzes query and selects appropriate tool(s)
3. **Tool Execution**: Selected tool(s) execute with merchant APIs
4. **Response Generation**: GPT generates natural language response using tool results

## 🛠️ Available Tools

| Tool | Purpose | When Used |
|------|---------|-----------|
| `search_catalog` | Find specific items | "Do you have pizza?", "Find chicken items" |
| `list_catalog` | Show all items | "Show me the menu", "What do you have?" |
| `get_item_price` | Get item prices | "How much is the burrito?", "What's the price of coffee?" |
| `get_catalog_stats` | Get catalog overview | "How many items do you have?", "What's your price range?" |

## 🚀 Usage Examples

### **CLI Interface:**
```bash
# Interactive mode
python main.py

# Single query
python main.py --query "How much is the burrito?"

# Show tools
python main.py --tools
```

### **Web Interface:**
```bash
# Start server
python web_app.py

# Open browser
http://localhost:5002
```

## 🔧 Key Features

- **🤖 Agentic**: LLM decides which tools to use
- **🔄 Reactive**: Responds to user intent dynamically
- **🛠️ Extensible**: Easy to add new tools
- **📊 Transparent**: Shows tool usage in verbose mode
- **🔗 Modular**: Each component is independent
- **🌐 Multi-interface**: CLI and web interfaces
- **🔐 Secure**: OAuth integration with merchant APIs

## 🎯 Benefits of Agentic Architecture

1. **Intelligent Tool Selection**: Agent chooses the right tool based on context
2. **Natural Language Understanding**: Handles various ways of asking the same question
3. **Extensibility**: Easy to add new capabilities by adding tools
4. **Transparency**: Can see which tools are being used
5. **Efficiency**: Only uses necessary tools for each query
6. **Maintainability**: Clean separation of concerns

## 🔮 Future Enhancements

- Add more specialized tools (inventory, orders, customers)
- Implement tool chaining for complex queries
- Add conversation memory and context
- Implement multi-step workflows
- Add tool result caching
- Implement tool usage analytics