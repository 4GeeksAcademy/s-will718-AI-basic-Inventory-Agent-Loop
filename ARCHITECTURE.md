# System Architecture & Implementation Guide

## Overview

The AI Inventory Agent is a fully integrated system for managing inventory through natural language. It combines three core components:

1. **FastAPI Backend** (api.py) - RESTful API for data persistence
2. **AI Agent Loop** (agent.py) - OODA loop for natural language processing
3. **Conversation Logger** - Append-only event log for auditability

## Component Details

### 1. FastAPI API Server (api.py)

#### Purpose
Provides a REST API for all inventory operations, with CSV-based persistence.

#### Key Classes

**Data Models (Pydantic)**
```python
class Product(BaseModel):
    id: str                # Unique identifier (auto-generated from name)
    name: str              # Product display name
    quantity: int          # Current stock level
    unit: str              # Unit of measure (bags, boxes, kg, etc.)
```

**Core Functions**

| Function | Purpose |
|----------|---------|
| `init_csv()` | Initialize products.csv with sample data |
| `read_products()` | Load all products from CSV |
| `write_products()` | Save products to CSV (overwrites file) |

#### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/products` | GET | List all products |
| `/products` | POST | Create new product |
| `/products/{id}` | GET | Get single product |
| `/products/{id}` | PUT | Update stock level |
| `/products/status/low-stock` | GET | List low-stock items |
| `/products/search/{query}` | GET | Search by name |
| `/health` | GET | Health check |

#### Data Persistence

Products are stored in `products.csv`:
```csv
id,name,quantity,unit
coffee_arabica,Arabica Coffee,50,bags
milk_oat,Oat Milk,50,cartons
chocolate,Dark Chocolate,23,boxes
```

**Design Decisions:**
- CSV format for simplicity and human-readability
- Auto-initialization on first startup
- Complete rewrite on each update (not append-only)
- Product ID generated from name (lowercase, underscore-separated)

### 2. AI Agent Loop (agent.py)

#### Purpose
Implements the OODA cycle for autonomous inventory management through natural language.

#### Architecture

```
User Input
    ↓
Agent.think_and_act()
    ├→ [Observe] Add message to history
    ├→ [Think] Call LLM with tools
    ├→ [Act] Execute tool calls
    ├→ [Update] Add results to history
    └→ Repeat until final response
    ↓
Final Response
```

#### Key Classes

**ConversationLogger**
- Manages CSV-based event logging
- Append-only format ensures data integrity
- Logs every actor (user, agent, tool)

```python
class LogEntry:
    actor: str              # 'user', 'agent', or 'tool'
    message: str            # Content of the event
    tool_call: str          # Name of tool (if applicable)
    timestamp: str          # ISO 8601 timestamp
```

**InventoryTools**
- Wraps HTTP client for API calls
- Implements tool methods called by LLM
- Handles product search and fuzzy matching

```python
def register_delivery(product_name: str, quantity: int) -> str
def log_sale(product_name: str, quantity: int) -> str
def add_product(name: str, quantity: int, unit: str) -> str
def list_products() -> str
def get_low_stock_alerts() -> str
def search_product(product_name: str) -> str
```

**InventoryAgent**
- Main orchestrator of the OODA loop
- Maintains message history for context
- Manages tool definitions for LLM

#### OODA Loop Implementation

```python
def think_and_act(self, user_message: str) -> str:
    # OBSERVE: Store user message
    self.message_history.append({"role": "user", "content": user_message})
    self.logger.log(LogEntry(actor="user", message=user_message))
    
    # THINK: Get LLM response with tool definitions
    response = self.client.chat.completions.create(
        model=LLM_MODEL,
        messages=self.message_history,
        tools=self.tool_definitions,
        tool_choice="auto"
    )
    
    # ACT: Execute tool calls in a loop
    while response.choices[0].finish_reason == "tool_calls":
        # For each tool call:
        #   1. Execute the tool
        #   2. Log the result
        #   3. Add to message history
        #   4. Get LLM response again
    
    # RESPOND: Return final message to user
    return final_response
```

#### Tool Definitions

The LLM receives these tool definitions:

```python
{
    "type": "function",
    "function": {
        "name": "register_delivery",
        "description": "Register incoming delivery...",
        "parameters": {
            "type": "object",
            "properties": {
                "product_name": {"type": "string"},
                "quantity": {"type": "integer"}
            }
        }
    }
}
```

#### Message History Example

```python
[
    {"role": "user", "content": "We received 30 oat milk"},
    {"role": "assistant", "content": "...", "tool_calls": [...]},
    {"role": "user", "content": [{"type": "tool_result", ...}]},
    {"role": "assistant", "content": "I've registered the delivery..."},
]
```

### 3. Conversation Logger

#### Purpose
Provides complete audit trail of all interactions.

#### Schema (conversation_log.csv)

```csv
actor,message,tool_call,timestamp
user,We received 30 units of oat milk,,2024-01-15T14:23:45.123456
agent,I'll help register that delivery,register_delivery,2024-01-15T14:23:45.234567
tool,✓ Registered delivery of 30 cartons,register_delivery,2024-01-15T14:23:45.345678
agent,I've registered the delivery of 30 cartons of oat milk. New stock: 50 cartons.,,2024-01-15T14:23:45.456789
```

#### Logging Decisions

- **Append-only**: Never overwrites previous entries
- **Actors**: user, agent, tool (clear attribution)
- **Tool column**: Records which tool was called (aids debugging)
- **Timestamps**: ISO 8601 format for consistency
- **Full message**: Complete text, not summaries

## Data Flow

### Delivery Registration Flow

```
User: "We received 30 oat milk"
  ↓ [ConversationLogger.log - actor: user]
Agent: Call LLM with message + tools
  ↓
LLM: "I should call register_delivery(product_name='oat milk', quantity=30)"
  ↓ [ConversationLogger.log - tool: register_delivery]
Agent: Execute tool
  ↓
API: PUT /products/oat_milk with {"quantity_change": 30}
  ↓
Database: Update products.csv (20 → 50)
  ↓ [ConversationLogger.log - tool result]
Agent: Feed result to LLM
  ↓
LLM: "I've registered the delivery of 30 cartons of oat milk"
  ↓ [ConversationLogger.log - actor: agent]
Agent: Display to user
```

### Low Stock Check Flow

```
User: "What's running low?"
  ↓
Agent: LLM decides to call get_low_stock_alerts()
  ↓
API: GET /products/status/low-stock
  ↓
Database: Read products.csv, filter quantity < 10
  ↓
API: Return [{id: "chocolate", quantity: 8, ...}]
  ↓
Agent: LLM formats response
  ↓
"⚠️ Dark Chocolate is running low: only 8 boxes left"
```

## Configuration

### Environment Variables
```bash
export GROQ_API_KEY='gsk-...'           # Required for agent
export LLM_MODEL='mixtral-8x7b-32768'   # Groq's fast open model
export LOW_STOCK_THRESHOLD=10           # Quantity threshold
export API_PORT=8000                    # API server port
```

### Runtime Settings
- **LLM Model**: Currently mixtral-8x7b-32768 (configurable in agent.py)
- **Low Stock Threshold**: 10 units (configurable in api.py)
- **API Timeout**: 10 seconds (httpx.Client timeout)
- **Message History**: Unlimited (kept in memory during session)

## Error Handling

### API Errors
- 400: Invalid input (e.g., negative stock)
- 404: Product not found
- 500: Server error

### Agent Errors
- Missing GROQ_API_KEY → System exits
- API unreachable → Returns error message to user
- Invalid tool arguments → LLM retries with clarification
- Tool execution fails → Logged and reported to user

## Security Considerations

1. **API Key Protection**
   - Never hardcoded
   - Required via environment variable
   - Passed to Groq via secure client

2. **Data Persistence**
   - CSV stored locally
   - No external database required
   - Logs append-only for audit trail

3. **Input Validation**
   - Pydantic validates all API inputs
   - LLM-generated tool calls validated before execution
   - SQL injection not applicable (CSV-based)

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Read products | <10ms | Full CSV scan |
| Write products | <10ms | Complete file rewrite |
| API request | 50-100ms | Network + processing |
| LLM call | 1-3s | External API call |
| Tool execution | 50-200ms | API + logging |
| Full OODA cycle | 2-5s | LLM dependent |

## Scalability

### Current Limitations
- Products stored in memory + CSV file
- No indexing or query optimization
- Single-threaded agent loop
- Full history kept in memory

### Future Improvements
- Database backend (PostgreSQL/SQLite)
- Product search indexing
- Concurrent agent instances
- Session-based history pruning
- Batch operations

## Testing Strategy

### Unit Tests (via test_api.py)
1. Health check endpoint
2. Product listing
3. Product search
4. Stock updates (delivery + sale)
5. Low-stock alerts
6. New product creation
7. Error handling

### Integration Tests
- Complete OODA loop cycle
- Multi-turn conversations
- Tool call accuracy
- Logging completeness

## Development Workflow

### Add New Tool
1. Implement method in `InventoryTools` class
2. Add tool definition to `self.tool_definitions` in `InventoryAgent.__init__`
3. Handle in `process_tool_call()` method
4. Test via agent conversation

### Add New API Endpoint
1. Create Pydantic model for request/response
2. Add FastAPI route with appropriate method
3. Update CSV read/write as needed
4. Test with curl or test_api.py

### Extend Logging
1. Add fields to `LogEntry` dataclass
2. Update CSV fieldnames in `ConversationLogger.ensure_file()`
3. Update write operations accordingly

## References

- [FastAPI Documentation](https://fastapi.tiangles.com/)
- [Groq API Documentation](https://console.groq.com/docs)
- [Groq Python SDK](https://github.com/groq/groq-python)
- [OODA Loop](https://en.wikipedia.org/wiki/OODA_loop)
