# AI-Powered Inventory Management Agent

A conversational inventory management system that lets you manage your stock through natural language. No dashboard needed—just talk to the system and it handles registering deliveries, logging sales, and alerting you when items run low.

## 🎯 Features

- **Natural Language Interface**: Tell the system what you need in plain English
  - "We received 30 units of oat milk"
  - "We sold 12 bags of arabica today"
  - "What products are running low?"
  - "Show me all products"

- **REST API Backend**: FastAPI-based inventory management system
  - Full CRUD operations for products
  - Real-time stock level tracking
  - Low-stock alerts
  - CSV-based data persistence

- **AI Agent Loop**: Autonomous reasoning engine following the OODA cycle
  - **Observe**: Receives user message
  - **Think**: Sends request to LLM with available tools
  - **Act**: Executes the appropriate API call
  - **Update**: Feeds result back to LLM for final response
  - Full conversation history maintained in memory

- **Complete Logging**: Every action is recorded
  - `conversation_log.csv` logs all events with timestamps
  - Tracks user messages, agent responses, and tool calls
  - Append-only format for data integrity

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  User Interface (CLI)                   │
└────────────────────────┬────────────────────────────────┘
                         │ Natural language input
                         ▼
┌─────────────────────────────────────────────────────────┐
│          AI Agent (agent.py) - OODA Loop                │
│  • Receives message                                      │
│  • Calls LLM with tool definitions                       │
│  • Executes tools via REST API                           │
│  • Logs all interactions                                 │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP requests
                         ▼
┌─────────────────────────────────────────────────────────┐
│        FastAPI Server (api.py)                          │
│  • List products                                         │
│  • Register new products                                 │
│  • Update stock levels                                   │
│  • Search products                                       │
│  • Get low-stock alerts                                  │
└────────────────────────┬────────────────────────────────┘
                         │ Read/Write
                         ▼
┌─────────────────────────────────────────────────────────┐
│          Persistent Storage                             │
│  • products.csv - Current inventory                      │
│  • conversation_log.csv - Interaction history            │
└─────────────────────────────────────────────────────────┘
```

## 📋 Data Storage

### products.csv
Stores the current inventory state:
```csv
id,name,quantity,unit
coffee_arabica,Arabica Coffee,50,bags
milk_oat,Oat Milk,20,cartons
sugar,Sugar,100,kg
```

### conversation_log.csv
Complete append-only log of all interactions:
```csv
actor,message,tool_call,timestamp
user,We received 30 units of oat milk,,2024-01-15T14:23:45.123456
agent,Calling register_delivery with {"product_name": "oat milk", "quantity": 30},register_delivery,2024-01-15T14:23:45.234567
tool,✓ Registered delivery of 30 cartons of Oat Milk. New stock: 50,register_delivery,2024-01-15T14:23:45.345678
agent,I've registered the delivery of 30 cartons of oat milk. Your new stock is now 50 cartons.,,2024-01-15T14:23:45.456789
```

## 🚀 Quick Start

### Prerequisites

- Python 3.15+
- Groq API key (set as `GROQ_API_KEY` environment variable) - get one at https://console.groq.com/keys
- `uv` package manager (comes with the dev container)

### Setup

1. **Install dependencies**:
```bash
uv sync
```

2. **Set your Groq API key**:
```bash
export GROQ_API_KEY='gsk-your-key-here'
```

### Running the System

**Option 1: One-command startup** (recommended)
```bash
GROQ_API_KEY='gsk-...' python run.py
```

**Option 2: Start API and agent separately**
```bash
# Terminal 1 - Start the API
uv run api.py

# Terminal 2 - Start the agent (in another terminal)
GROQ_API_KEY='gsk-...' uv run agent.py
```

**Option 3: Using the bash script**
```bash
export GROQ_API_KEY='gsk-...'
bash start.sh
```

## 💬 Usage Examples

Once the agent is running, you can interact with it:

```
You: We received 30 units of oat milk
Agent: ✓ I've registered the delivery of 30 cartons of oat milk. 
       Your new stock is now 50 cartons.

You: We sold 12 bags of arabica today
Agent: ✓ I've logged the sale of 12 bags of Arabica Coffee. 
       Your new stock is now 38 bags.

You: What products are running low?
Agent: ⚠️ 1 product(s) running low on stock:
       - Dark Chocolate: only 8 boxes left (threshold: 10)

You: Show me everything
Agent: Current inventory:
       - Arabica Coffee: 38 bags
       - Robusta Coffee: 30 bags
       - Oat Milk: 50 cartons
       - Almond Milk: 15 cartons
       - Sugar: 100 kg
       - Dark Chocolate: 8 boxes
```

## 🧠 How the OODA Loop Works

1. **Observe**: Agent reads your message: *"We received 30 units of oat milk"*

2. **Think**: Agent sends to LLM:
   ```json
   {
     "role": "user",
     "content": "We received 30 units of oat milk"
   }
   ```
   LLM responds: *"I should call register_delivery with product_name='oat milk' and quantity=30"*

3. **Act**: Agent calls the API:
   ```
   PUT /products/oat_milk
   {"quantity_change": 30}
   ```
   API responds: *New stock is 50 cartons*

4. **Update**: Agent feeds result back to LLM:
   ```json
   {
     "role": "user",
     "content": {
       "type": "tool_result",
       "content": "✓ Registered delivery of 30 cartons of Oat Milk. New stock: 50"
     }
   }
   ```
   LLM generates final response: *"I've registered the delivery..."*

5. **Respond**: Agent prints response to user

This entire cycle is logged to `conversation_log.csv` for complete auditability.

## 🛠️ API Endpoints

The FastAPI server provides these endpoints:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/products` | List all products |
| POST | `/products` | Register a new product |
| GET | `/products/{product_id}` | Get product details |
| PUT | `/products/{product_id}` | Update stock level |
| GET | `/products/status/low-stock` | Get low-stock alerts |
| GET | `/products/search/{query}` | Search products by name |
| GET | `/health` | Health check |

Example:
```bash
# List all products
curl http://localhost:8000/products

# Register a delivery
curl -X PUT http://localhost:8000/products/oat_milk \
  -H "Content-Type: application/json" \
  -d '{"quantity_change": 30}'

# Check low stock
curl http://localhost:8000/products/status/low-stock
```

## 🤖 Available Tools for the Agent

The LLM can use these tools when reasoning about your request:

1. **list_products** - Get all products and their stock levels
2. **get_low_stock_alerts** - Find products running low
3. **register_delivery** - Add units to a product
4. **log_sale** - Remove units from a product
5. **add_product** - Register a new product
6. **search_product** - Find a specific product

## 📝 Customizing the Product Catalog

The initial inventory is defined in `api.py` in the `init_csv()` function. Edit the product list to match your needs:

```python
writer.writerows([
    {"id": "product_id", "name": "Product Name", "quantity": 100, "unit": "boxes"},
    # Add more products...
])
```

You can also add products dynamically by telling the agent:
```
You: Add 50 kg of whole beans in bags
Agent: ✓ Added new product: whole beans with initial stock of 50 bags
```

## 🔍 Monitoring & Logs

### View conversation log
```bash
cat conversation_log.csv

# Or pretty-print it
uv run -c "import csv; logs = csv.DictReader(open('conversation_log.csv')); [print(f'{row[\"actor\"]}: {row[\"message\"]}') for row in logs]"
```

### Check products.csv
```bash
cat products.csv
```

## ⚙️ Configuration

Key settings in the code:

- **API Port**: Change `8000` in `api.py` and `run.py`
- **LLM Model**: Change `LLM_MODEL = "gpt-3.5-turbo"` in `agent.py` to use different models
- **Low Stock Threshold**: Change `LOW_STOCK_THRESHOLD = 10` in `api.py`

## 🐛 Troubleshooting

**"GROQ_API_KEY not set"**
```bash
export GROQ_API_KEY='gsk-...'
```

Get a free API key at https://console.groq.com/keys

**"Connection refused" on port 8000**
- Make sure the API server is running in another terminal
- Or use `python run.py` to start both automatically

**"Products file not found"**
- API will auto-create `products.csv` on first run

**Agent seems stuck**
- Press `Ctrl+C` to interrupt
- Check that API is running: `curl http://localhost:8000/health`

## 📚 Project Structure

```
.
├── api.py                    # FastAPI server & data layer
├── agent.py                  # AI agent with OODA loop
├── run.py                    # Startup script
├── start.sh                  # Bash startup script
├── products.csv              # Current inventory (auto-created)
├── conversation_log.csv      # Interaction history (auto-created)
├── pyproject.toml            # Dependencies
└── README.md                 # This file
```

## 🎓 Key Concepts

### OODA Loop
Observe → Think → Act → Update (Repeat)
- An efficient cycle for AI decision-making
- Keeps agent reasoning grounded in real data
- Complete message history enables context-aware responses

### Tool Use (Function Calling)
- LLM decides which tool to use
- Agent executes tool and feeds result back
- Multiple tool calls per interaction supported
- Fully transparent logging of all decisions

### CSV-Based Persistence
- Simple, human-readable storage
- No database needed
- Easy to audit and backup
- Append-only conversation log for data integrity

## 🚀 Future Enhancements

- Multi-user sessions with authentication
- Notifications for low-stock alerts
- Historical analytics and trends
- Webhook integrations for external systems
- Web UI dashboard (optional, not required)
- Batch operations (import/export CSV)
- Advanced search and filtering
- Predictive analytics for reordering

## 📄 License

This project is part of the 4Geeks Academy curriculum.

---

Built with ❤️ using Python, FastAPI, and Groq

