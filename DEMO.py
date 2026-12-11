#!/usr/bin/env python3
"""
Visual Demo of the AI Inventory Agent System

This file documents what the system looks like in action.
"""

SYSTEM_DEMO = """

╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║              🤖 AI-POWERED INVENTORY MANAGEMENT AGENT 🤖                  ║
║                                                                            ║
║          Manage your inventory through natural language conversation      ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝


─────────────────────────────────────────────────────────────────────────────
 SYSTEM STARTUP
─────────────────────────────────────────────────────────────────────────────

$ export OPENAI_API_KEY='sk-...'
$ python run.py

1️⃣  Starting FastAPI server...
✓ API server is running at http://localhost:8000

2️⃣  Starting AI Agent...

============================================================
🤖 AI Inventory Agent
============================================================
Welcome! I can help you manage your inventory.
You can tell me things like:
  - 'We received 30 units of oat milk'
  - 'We sold 12 bags of arabica today'
  - 'What products are running low?'
  - 'Show me all products'

Type 'exit' or 'quit' to end the session.


─────────────────────────────────────────────────────────────────────────────
 CONVERSATION SESSION EXAMPLE 1: Checking Inventory
─────────────────────────────────────────────────────────────────────────────

You: Show me all products

[Agent processing...]
  → Calling list_products tool
  → Received: 6 products from API
  → Formatting response

Agent: Here's your current inventory:
       • Arabica Coffee: 50 bags
       • Robusta Coffee: 30 bags
       • Oat Milk: 50 cartons
       • Almond Milk: 15 cartons
       • Sugar: 100 kg
       • Dark Chocolate: 23 boxes

[Logged to conversation_log.csv]


─────────────────────────────────────────────────────────────────────────────
 CONVERSATION SESSION EXAMPLE 2: Registering a Delivery
─────────────────────────────────────────────────────────────────────────────

You: We just received 20 bags of arabica coffee

[Agent OODA Loop]
  Observe: Stored user message
  
  Think: Sending to LLM with 6 tool definitions
  → LLM decides: "This is a delivery registration"
  → LLM selects: register_delivery tool
  → LLM arguments: product_name='arabica coffee', quantity=20
  
  Act: Executing tool
  → API call: PUT /products/coffee_arabica
  → Payload: {"quantity_change": 20}
  → API response: quantity now 70 bags
  
  Update: Injecting result back to LLM
  → LLM generates final response
  
Agent: ✓ I've registered the delivery of 20 bags of Arabica Coffee.
       Your new stock is now 70 bags.

[Logged to conversation_log.csv]
  - User message: "We just received 20 bags of arabica coffee"
  - Tool call: register_delivery(product_name='arabica', quantity=20)
  - Tool result: Updated stock to 70
  - Agent response: Confirmation message


─────────────────────────────────────────────────────────────────────────────
 CONVERSATION SESSION EXAMPLE 3: Logging a Sale
─────────────────────────────────────────────────────────────────────────────

You: We sold 8 bags of robusta today

Agent: ✓ I've logged the sale of 8 bags of Robusta Coffee.
       Your new stock is now 22 bags.


─────────────────────────────────────────────────────────────────────────────
 CONVERSATION SESSION EXAMPLE 4: Checking Low Stock
─────────────────────────────────────────────────────────────────────────────

You: What products are running low?

[Agent processes...]
  → Calling get_low_stock_alerts tool
  → Threshold: 10 units
  → Found 1 product below threshold

Agent: ⚠️  1 product(s) running low on stock:
       - Dark Chocolate: 23 boxes (threshold: 10)

       Note: All other products have healthy stock levels!


─────────────────────────────────────────────────────────────────────────────
 CONVERSATION SESSION EXAMPLE 5: Multi-Turn Reasoning
─────────────────────────────────────────────────────────────────────────────

You: How much coffee do we have total?

Agent: Let me check that for you.
       
       Current coffee inventory:
       • Arabica Coffee: 70 bags
       • Robusta Coffee: 22 bags
       
       Total: 92 bags of coffee

You: We need at least 100 bags total. How much more should we order?

Agent: Based on your current inventory:
       - Total coffee: 92 bags
       - Minimum target: 100 bags
       - Additional needed: 8 bags
       
       I'd recommend ordering at least 10 bags to have some buffer.
       Would you like me to help you manage this order?


─────────────────────────────────────────────────────────────────────────────
 CONVERSATION SESSION EXAMPLE 6: Adding New Products
─────────────────────────────────────────────────────────────────────────────

You: Add 50 boxes of earl grey tea to our inventory

Agent: ✓ Added new product: Earl Grey Tea with initial stock of 50 boxes

You: Show me everything

Agent: Current inventory (7 products):
       • Almond Milk: 15 cartons
       • Arabica Coffee: 70 bags
       • Dark Chocolate: 23 boxes
       • Earl Grey Tea: 50 boxes ← NEW!
       • Oat Milk: 50 cartons
       • Robusta Coffee: 22 bags
       • Sugar: 100 kg


─────────────────────────────────────────────────────────────────────────────
 CONVERSATION LOG OUTPUT (conversation_log.csv)
─────────────────────────────────────────────────────────────────────────────

After the above interactions, your conversation_log.csv contains:

actor,message,tool_call,timestamp
user,Show me all products,,2024-01-15T14:23:45.123456
tool,Here's your current inventory: 6 products found,list_products,2024-01-15T14:23:46.234567
agent,I've retrieved your inventory data for you,, 2024-01-15T14:23:47.345678
user,We just received 20 bags of arabica coffee,,2024-01-15T14:24:30.456789
tool,✓ Registered delivery of 20 bags. New stock: 70,register_delivery,2024-01-15T14:24:31.567890
agent,I've registered the delivery of 20 bags...,, 2024-01-15T14:24:32.678901
user,We sold 8 bags of robusta today,,2024-01-15T14:25:00.789012
tool,✓ Logged sale of 8 bags. New stock: 22,log_sale,2024-01-15T14:25:01.890123
agent,I've logged the sale of 8 bags...,, 2024-01-15T14:25:02.901234
user,What products are running low?,,2024-01-15T14:25:30.012345
tool,⚠️ 1 product running low: Dark Chocolate (23 boxes),get_low_stock_alerts,2024-01-15T14:25:31.123456
agent,I found 1 product running low...,, 2024-01-15T14:25:32.234567
user,Add 50 boxes of earl grey tea,,2024-01-15T14:26:00.345678
tool,✓ Added new product: Earl Grey Tea,add_product,2024-01-15T14:26:01.456789
agent,I've added the new product...,, 2024-01-15T14:26:02.567890


─────────────────────────────────────────────────────────────────────────────
 PRODUCTS.CSV STATE (Current Inventory)
─────────────────────────────────────────────────────────────────────────────

id,name,quantity,unit
coffee_arabica,Arabica Coffee,70,bags
coffee_robusta,Robusta Coffee,22,bags
milk_oat,Oat Milk,50,cartons
milk_almond,Almond Milk,15,cartons
sugar,Sugar,100,kg
chocolate,Dark Chocolate,23,boxes
earl_grey_tea,Earl Grey Tea,50,boxes


─────────────────────────────────────────────────────────────────────────────
 API ENDPOINTS IN ACTION
─────────────────────────────────────────────────────────────────────────────

The agent uses these endpoints internally (all via HTTP):

GET /products
  → Returns all 7 products as JSON

PUT /products/coffee_arabica
  → Updates stock level
  → Payload: {"quantity_change": 20}
  → Returns updated product

GET /products/status/low-stock
  → Returns products below threshold
  → Shows: Dark Chocolate (23 boxes)

POST /products
  → Creates new product
  → Payload: {"name": "Earl Grey Tea", "quantity": 50, "unit": "boxes"}

GET /products/search/tea
  → Searches by name
  → Returns: Earl Grey Tea


─────────────────────────────────────────────────────────────────────────────
 BEHIND THE SCENES: OODA LOOP IN ACTION
─────────────────────────────────────────────────────────────────────────────

User Input: "We sold 8 bags of robusta today"
    ↓
OBSERVE:
  Agent stores message in memory
  Logs: actor=user, message="We sold 8 bags of robusta today"
    ↓
THINK:
  Agent sends to LLM:
  {
    "role": "user",
    "content": "We sold 8 bags of robusta today",
    "tools": [
      {
        "name": "log_sale",
        "parameters": {...}
      },
      ... (5 other tools)
    ]
  }
  
  LLM Reasoning:
  "The user is reporting a sale. I should use the log_sale tool
   with product_name='robusta coffee' and quantity=8"
    ↓
ACT:
  Agent executes: tools.log_sale("robusta coffee", 8)
  
  Tool execution:
  1. Search for product: GET /products/search/robusta
     → Found: coffee_robusta with 30 bags
  2. Check stock: 30 >= 8 ✓
  3. Update stock: PUT /products/coffee_robusta
     → {"quantity_change": -8}
  4. Result: 30 - 8 = 22 bags
  
  Logs: actor=tool, message="✓ Logged sale...", tool_call=log_sale
    ↓
UPDATE:
  Agent injects result back to LLM:
  {
    "role": "user",
    "content": {
      "type": "tool_result",
      "content": "✓ Logged sale of 8 bags. New stock: 22"
    }
  }
  
  LLM generates response:
  "I've logged the sale of 8 bags of Robusta Coffee.
   Your new stock is now 22 bags."
    ↓
RESPOND:
  Agent prints to user: "✓ I've logged the sale of 8 bags..."
  Logs: actor=agent, message="✓ I've logged the sale..."


─────────────────────────────────────────────────────────────────────────────
 SESSION END
─────────────────────────────────────────────────────────────────────────────

You: exit

Agent: Goodbye! Your inventory data has been saved.

[System cleanup]
  ✓ All inventory updates persisted to products.csv
  ✓ All interactions logged to conversation_log.csv
  ✓ Session ended gracefully


═════════════════════════════════════════════════════════════════════════════
 KEY FEATURES DEMONSTRATED
═════════════════════════════════════════════════════════════════════════════

✓ Natural Language Input
  - User speaks naturally, no special syntax needed
  
✓ Autonomous Reasoning (OODA Loop)
  - Agent decides what tool to use
  - Executes API calls
  - Formats responses
  
✓ Multi-Turn Context
  - Agent remembers prior interactions
  - Can reason about related information
  
✓ Complete Audit Trail
  - Every interaction logged
  - Tools called are recorded
  - Timestamps included
  - Append-only format
  
✓ Data Persistence
  - Inventory state saved between sessions
  - Logs accumulate over time
  - Human-readable CSV format
  
✓ Error Handling
  - Invalid stock levels caught
  - Product not found errors handled
  - Graceful failure messages


═════════════════════════════════════════════════════════════════════════════
 FILES CREATED/MODIFIED DURING SESSION
═════════════════════════════════════════════════════════════════════════════

Before Session:
  products.csv (initial inventory)

After Session:
  products.csv (updated with new stock levels)
  conversation_log.csv (new interaction records)


═════════════════════════════════════════════════════════════════════════════

This demo shows the complete workflow of the AI Inventory Agent system.

For more information:
  - Quick start: See QUICKSTART.md
  - Full guide: See README.md
  - Architecture: See ARCHITECTURE.md
  - System overview: See SYSTEM_SUMMARY.md

═════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(SYSTEM_DEMO)
