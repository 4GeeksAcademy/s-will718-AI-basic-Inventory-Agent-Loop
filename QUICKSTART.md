# Quick Start Guide

## Prerequisites

- Python 3.15+
- Groq API key (get one at https://console.groq.com/keys)
- `uv` package manager (pre-installed in dev container)

## 1. Set Your Groq API Key

```bash
export GROQ_API_KEY='gsk-your-key-here'
```

You can verify it's set with:
```bash
echo $GROQ_API_KEY
```

## 2. Install Dependencies

```bash
uv sync
```

This will install:
- FastAPI (REST API framework)
- Uvicorn (ASGI server)
- Groq (LLM client)
- Python-dotenv (environment configuration)
- httpx (HTTP client)

## 3. Run the System

### Option A: All-in-One Command (Recommended)
```bash
GROQ_API_KEY='gsk-...' python run.py
```

This starts the API server automatically and then runs the agent.

### Option B: Interactive Menu
```bash
python main.py
```

Then select option 1 to run the full system.

### Option C: Manual Start (Two Terminals)

**Terminal 1 - API Server:**
```bash
uv run api.py
```

**Terminal 2 - Agent (wait for API to start):**
```bash
GROQ_API_KEY='gsk-...' uv run agent.py
```

### Option D: Test API First
```bash
# Terminal 1 - Start API
uv run api.py

# Terminal 2 - Run tests
python test_api.py
```

## 4. Using the Agent

Once running, you can interact naturally:

```
You: Show me all products
Agent: Current inventory:
       - Arabica Coffee: 50 bags
       - Robusta Coffee: 30 bags
       - Oat Milk: 50 cartons
       - Almond Milk: 15 cartons
       - Sugar: 100 kg
       - Dark Chocolate: 23 boxes

You: We received 20 bags of arabica
Agent: ✓ I've registered the delivery of 20 bags of Arabica Coffee. 
       Your new stock is now 70 bags.

You: We sold 5 bags of robusta
Agent: ✓ I've logged the sale of 5 bags of Robusta Coffee. 
       Your new stock is now 25 bags.

You: What's running low?
Agent: All products have good stock levels. Nothing running low!

You: Add 15 boxes of tea
Agent: ✓ Added new product: tea with initial stock of 15 boxes

You: quit
Agent: Goodbye! Your inventory data has been saved.
```

## 5. Check Your Logs

View the conversation history:
```bash
python main.py
# Select option 5 to view logs
```

Or directly:
```bash
cat conversation_log.csv
```

## Example Conversation Session

```
🤖 AI Inventory Agent
============================================================
Welcome! I can help you manage your inventory.

You: Inventory status
Agent: Current inventory:
       - Arabica Coffee: 50 bags
       - Robusta Coffee: 30 bags
       - Oat Milk: 50 cartons
       - Almond Milk: 15 cartons
       - Sugar: 100 kg
       - Dark Chocolate: 23 boxes

You: What's low?
Agent: All products have good stock levels. Nothing running low!

You: We just received a delivery of 25 boxes of dark chocolate
Agent: ✓ I've registered the delivery of 25 boxes of Dark Chocolate.
       Your new stock is now 48 boxes.

You: We sold 12 cartons of oat milk
Agent: ✓ I've logged the sale of 12 cartons of Oat Milk.
       Your new stock is now 38 cartons.

You: What about sugar and coffee?
Agent: Here's the status of those products:
       - Arabica Coffee: 50 bags
       - Robusta Coffee: 30 bags
       - Sugar: 100 kg
       All have good stock levels.

You: Show low stock alerts
Agent: All products have good stock levels. Nothing running low!

You: Set the threshold to 30 and check again
Agent: I'll check what items fall below 30 units:
       - Almond Milk: 15 cartons
       - Dark Chocolate: 48 boxes
       Note: I checked items below 30. The low-stock threshold in the system is 10.
       
You: Reorder 50 boxes of dark chocolate
Agent: ✓ I've registered the delivery of 50 boxes of Dark Chocolate.
       Your new stock is now 98 boxes.

You: exit
Agent: Goodbye! Your inventory data has been saved.
```

## Troubleshooting

### API won't start
```
Error: Address already in use
```
Solution: Another process is using port 8000
```bash
# Find and kill the process
lsof -i :8000
kill -9 <PID>
```

### GROQ_API_KEY error
```
Error: GROQ_API_KEY environment variable not set
```
Solution: Set the key before running
```bash
export GROQ_API_KEY='gsk-your-key-here'
uv run agent.py
```

Get a free Groq API key at: https://console.groq.com/keys

### Connection refused
```
Error: Connection refused at localhost:8000
```
Solution: Make sure API server is running in another terminal
```bash
# Terminal 1
uv run api.py

# Terminal 2 (after API starts)
GROQ_API_KEY='gsk-...' uv run agent.py
```

### LLM times out
```
Groq timeout error
```
Solution: 
- Check your internet connection
- Verify your API key is correct
- Try a simpler request first
- Check Groq status at their console

## File Structure

After running, you'll see:

```
.
├── api.py                      # API server
├── agent.py                    # AI agent
├── main.py                     # Menu interface
├── run.py                      # Startup helper
├── test_api.py                 # API test script
├── products.csv                # ✨ CREATED: Current inventory
├── conversation_log.csv        # ✨ CREATED: Chat history
├── README.md                   # Full documentation
├── ARCHITECTURE.md             # Technical details
├── QUICKSTART.md              # This file
└── ...
```

## Key Files Explained

| File | Purpose | Auto-Created |
|------|---------|--------------|
| `products.csv` | Current inventory state | ✓ Yes (on first API start) |
| `conversation_log.csv` | Complete chat history | ✓ Yes (on first agent message) |
| `api.py` | REST API server | - |
| `agent.py` | AI agent loop | - |

## Next Steps

1. ✅ Set GROQ_API_KEY
2. ✅ Run `python run.py` or start both servers
3. ✅ Talk to the agent naturally
4. ✅ Check conversation_log.csv to see the logs
5. ✅ Type `exit` to end the session

## Learning More

- **Full README**: See [README.md](README.md)
- **Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
- **API Docs**: Available at http://localhost:8000/docs when server is running
- **Source Code**: Review [agent.py](/agent.py) for OODA loop implementation

## Support

For issues:
1. Check the error message
2. Review the Troubleshooting section above
3. Verify all prerequisites are installed
4. Check that GROQ_API_KEY is set correctly (get one at https://console.groq.com/keys)
5. Ensure the API server is running

---

**You're all set!** 🚀

Run `python run.py` and start managing your inventory through natural language.

