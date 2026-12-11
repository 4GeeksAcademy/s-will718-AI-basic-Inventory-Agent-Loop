"""
AI Agent for inventory management running the OODA loop.

The agent follows this cycle:
  Observe (read user input)
    → Think (send to LLM with tool definitions)
      → Act (call the tool the LLM selected)
        → Update (inject the result back into the LLM context)
          → Repeat until the LLM gives a final response

Every interaction is logged to conversation_log.csv with:
  actor, message, tool_call, timestamp
"""

import csv
import os
import sys
import json
import httpx
from datetime import datetime
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass  # .env will still work via os.getenv even without dotenv

# Try to import from groq package
try:
    from groq import Groq
except ImportError:
    print("Error: Groq library not found. Install with: uv add groq")
    sys.exit(1)

# Configuration
API_BASE_URL = "http://localhost:8000"
# Qwen 3.8 (27B) - Fast, capable, and reliable alternative to Mixtral
# Models tested: qwen/qwen3.8-27b (best), openai/gpt-oss-20b, openai/gpt-oss-120b
LLM_MODEL = "qwen/qwen3.8-27b"
CONVERSATION_LOG_FILE = Path(__file__).parent / "conversation_log.csv"
DATA_DIR = Path(__file__).parent


@dataclass
class LogEntry:
    """Represents a single entry in the conversation log"""
    actor: str  # 'user', 'agent', or 'tool'
    message: str
    tool_call: str = ""
    timestamp: str = ""

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()


class ConversationLogger:
    """Handles logging of all conversation events to CSV"""

    def __init__(self, log_file: Path = CONVERSATION_LOG_FILE):
        self.log_file = log_file
        self.ensure_file()

    def ensure_file(self):
        """Create log file with headers if it doesn't exist"""
        if not self.log_file.exists():
            with open(self.log_file, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["actor", "message", "tool_call", "timestamp"])
                writer.writeheader()

    def log(self, entry: LogEntry):
        """Append a log entry to the conversation log (append-only)"""
        with open(self.log_file, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["actor", "message", "tool_call", "timestamp"])
            writer.writerow({
                "actor": entry.actor,
                "message": entry.message,
                "tool_call": entry.tool_call,
                "timestamp": entry.timestamp
            })
        print(f"[LOG] {entry.actor}: {entry.message[:80]}")


class InventoryTools:
    """Tools available to the agent for inventory management"""

    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
        self.client = httpx.Client(timeout=10.0)

    def _make_request(self, method: str, endpoint: str, **kwargs):
        """Make HTTP request to API"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.client.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            return {"error": str(e), "status": "failed"}

    def list_products(self) -> str:
        """Get list of all products in inventory"""
        result = self._make_request("GET", "/products")
        if "error" in result:
            return json.dumps({"error": result["error"]})
        
        products_text = "Current inventory:\n"
        for product in result:
            products_text += f"  - {product['name']}: {product['quantity']} {product['unit']}\n"
        return products_text

    def get_low_stock_alerts(self) -> str:
        """Get products running low on stock"""
        result = self._make_request("GET", "/products/status/low-stock")
        if "error" in result:
            return json.dumps({"error": result["error"]})
        
        if not result.get("low_stock_items"):
            return "All products have good stock levels. Nothing running low!"
        
        alerts_text = f"⚠️  {result['count']} product(s) running low on stock:\n"
        for item in result["low_stock_items"]:
            alerts_text += f"  - {item['name']}: only {item['quantity']} {item['unit']} left (threshold: {item['threshold']})\n"
        return alerts_text

    def register_delivery(self, product_name: str, quantity: int) -> str:
        """Register incoming delivery for a product"""
        # First search for the product
        result = self._make_request("GET", f"/products/search/{product_name}")
        if "error" in result or not result:
            return f"Error: Could not find product '{product_name}'"
        
        product = result[0] if isinstance(result, list) else result
        product_id = product.get("id")
        
        # Update stock
        update_result = self._make_request("PUT", f"/products/{product_id}", 
                                           json={"quantity_change": quantity})
        
        if "error" in update_result:
            return f"Error updating stock: {update_result['error']}"
        
        return f"✓ Registered delivery of {quantity} {product['unit']} of {product['name']}. New stock: {update_result.get('quantity', 'unknown')}"

    def log_sale(self, product_name: str, quantity: int) -> str:
        """Log a sale (reduce stock)"""
        # First search for the product
        result = self._make_request("GET", f"/products/search/{product_name}")
        if "error" in result or not result:
            return f"Error: Could not find product '{product_name}'"
        
        product = result[0] if isinstance(result, list) else result
        product_id = product.get("id")
        current_qty = product.get("quantity", 0)
        
        if current_qty < quantity:
            return f"Error: Not enough stock. {product['name']} has {current_qty} {product['unit']}, but you're trying to sell {quantity}"
        
        # Update stock (negative quantity for sale)
        update_result = self._make_request("PUT", f"/products/{product_id}", 
                                           json={"quantity_change": -quantity})
        
        if "error" in update_result:
            return f"Error updating stock: {update_result['error']}"
        
        return f"✓ Logged sale of {quantity} {product['unit']} of {product['name']}. New stock: {update_result.get('quantity', 'unknown')}"

    def add_product(self, name: str, quantity: int, unit: str) -> str:
        """Add a new product to inventory"""
        result = self._make_request("POST", "/products",
                                   json={"name": name, "quantity": quantity, "unit": unit})
        
        if "error" in result or "detail" in result:
            error_msg = result.get("error") or result.get("detail")
            return f"Error: Could not add product. {error_msg}"
        
        return f"✓ Added new product: {result['name']} with initial stock of {result['quantity']} {result['unit']}"

    def search_product(self, product_name: str) -> str:
        """Search for a specific product"""
        result = self._make_request("GET", f"/products/search/{product_name}")
        
        if isinstance(result, dict) and "error" in result:
            return f"No products found matching '{product_name}'"
        
        if isinstance(result, dict) and "detail" in result:
            return result["detail"]
        
        products_text = f"Found product(s) matching '{product_name}':\n"
        if isinstance(result, list):
            for product in result:
                products_text += f"  - {product['name']}: {product['quantity']} {product['unit']}\n"
        else:
            products_text += f"  - {result['name']}: {result['quantity']} {result['unit']}\n"
        
        return products_text


class InventoryAgent:
    """AI Agent that manages inventory through natural language interaction"""

    def __init__(self):
        # Check for API key
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            print("Error: GROQ_API_KEY environment variable not set")
            print("Set it with: export GROQ_API_KEY='gsk-...'")
            sys.exit(1)
        
        self.client = Groq(api_key=self.api_key)
        self.tools = InventoryTools()
        self.logger = ConversationLogger()
        self.message_history = []
        
        # Define tools for the LLM
        self.tool_definitions = [
            {
                "type": "function",
                "function": {
                    "name": "list_products",
                    "description": "Get a list of all products currently in inventory with their quantities and units",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_low_stock_alerts",
                    "description": "Get a list of products that are running low on stock (below the threshold)",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "register_delivery",
                    "description": "Register an incoming delivery to add stock to a product. Use this when receiving new inventory.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_name": {
                                "type": "string",
                                "description": "Name or partial name of the product to update"
                            },
                            "quantity": {
                                "type": "integer",
                                "description": "Number of units received"
                            }
                        },
                        "required": ["product_name", "quantity"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "log_sale",
                    "description": "Log a sale by reducing the stock of a product. Use this when items are sold.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_name": {
                                "type": "string",
                                "description": "Name or partial name of the product that was sold"
                            },
                            "quantity": {
                                "type": "integer",
                                "description": "Number of units sold"
                            }
                        },
                        "required": ["product_name", "quantity"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "add_product",
                    "description": "Add a new product to the inventory system",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "name": {
                                "type": "string",
                                "description": "Name of the new product"
                            },
                            "quantity": {
                                "type": "integer",
                                "description": "Initial quantity in stock"
                            },
                            "unit": {
                                "type": "string",
                                "description": "Unit of measure (e.g., 'bags', 'boxes', 'cartons', 'kg')"
                            }
                        },
                        "required": ["name", "quantity", "unit"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_product",
                    "description": "Search for a product by name to get its current stock level",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "product_name": {
                                "type": "string",
                                "description": "Name or partial name of the product to search for"
                            }
                        },
                        "required": ["product_name"]
                    }
                }
            }
        ]

    def process_tool_call(self, tool_name: str, tool_input: dict) -> str:
        """Execute a tool call and return the result"""
        self.logger.log(LogEntry(
            actor="tool",
            message=f"Calling {tool_name} with {json.dumps(tool_input)}",
            tool_call=tool_name
        ))
        
        if tool_name == "list_products":
            result = self.tools.list_products()
        elif tool_name == "get_low_stock_alerts":
            result = self.tools.get_low_stock_alerts()
        elif tool_name == "register_delivery":
            result = self.tools.register_delivery(
                product_name=tool_input.get("product_name"),
                quantity=tool_input.get("quantity", 0)
            )
        elif tool_name == "log_sale":
            result = self.tools.log_sale(
                product_name=tool_input.get("product_name"),
                quantity=tool_input.get("quantity", 0)
            )
        elif tool_name == "add_product":
            result = self.tools.add_product(
                name=tool_input.get("name"),
                quantity=tool_input.get("quantity", 0),
                unit=tool_input.get("unit", "units")
            )
        elif tool_name == "search_product":
            result = self.tools.search_product(tool_input.get("product_name"))
        else:
            result = f"Unknown tool: {tool_name}"
        
        # Log the tool result
        self.logger.log(LogEntry(
            actor="tool",
            message=result,
            tool_call=tool_name
        ))
        
        return result

    def think_and_act(self, user_message: str) -> str:
        """
        Main OODA loop iteration:
        Think: Send to LLM
        Act: Call selected tool(s)
        Update: Inject results back into context
        """
        # Observe: User input already received
        self.logger.log(LogEntry(actor="user", message=user_message))
        self.message_history.append({
            "role": "user",
            "content": user_message
        })

        # Think: Call LLM with tool definitions
        response = self.client.chat.completions.create(
            model=LLM_MODEL,
            messages=self.message_history,
            tools=self.tool_definitions,
            tool_choice="auto"
        )

        # Process the response in a loop until we get a final response (no tool calls)
        while response.choices[0].finish_reason == "tool_calls":
            assistant_message = response.choices[0].message
            
            # Add assistant's message to history
            assistant_content = assistant_message.content if assistant_message.content else ""
            self.message_history.append({
                "role": "assistant",
                "content": assistant_content
            })
            
            # Also add tool_calls separately if present
            if assistant_message.tool_calls:
                # Store tool calls info for the next message
                self.message_history[-1]["tool_calls"] = [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message.tool_calls
                ]

            # Act: Process each tool call
            tool_results = []
            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                tool_input = json.loads(tool_call.function.arguments)
                tool_result = self.process_tool_call(tool_name, tool_input)
                tool_results.append({
                    "tool_call_id": tool_call.id,
                    "result": tool_result
                })

            # Update: Add each tool result as a separate user message with tool_result content
            for tool_result in tool_results:
                self.message_history.append({
                    "role": "user",
                    "content": tool_result["result"]
                })

            # Think again: Get LLM's response with tool results
            response = self.client.chat.completions.create(
                model=LLM_MODEL,
                messages=self.message_history,
                tools=self.tool_definitions,
                tool_choice="auto"
            )

        # Extract final response
        final_response = response.choices[0].message.content or "No response"
        
        # Add agent's final response to history
        self.message_history.append({
            "role": "assistant",
            "content": final_response
        })
        
        # Log agent's response
        self.logger.log(LogEntry(actor="agent", message=final_response))
        
        return final_response

    def run(self):
        """Main agent loop - conversation with user"""
        print("\n" + "="*60)
        print("🤖 AI Inventory Agent")
        print("="*60)
        print("Welcome! I can help you manage your inventory.")
        print("You can tell me things like:")
        print("  - 'We received 30 units of oat milk'")
        print("  - 'We sold 12 bags of arabica today'")
        print("  - 'What products are running low?'")
        print("  - 'Show me all products'")
        print("\nType 'exit' or 'quit' to end the session.\n")

        while True:
            try:
                # Observe: Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["exit", "quit", "bye"]:
                    print("\nAgent: Goodbye! Your inventory data has been saved.")
                    self.logger.log(LogEntry(actor="user", message="[SESSION ENDED]"))
                    break
                
                # Think and Act: Process through OODA loop
                response = self.think_and_act(user_input)
                print(f"\nAgent: {response}\n")
                
            except KeyboardInterrupt:
                print("\n\nAgent: Session ended by user.")
                self.logger.log(LogEntry(actor="user", message="[SESSION INTERRUPTED]"))
                break
            except Exception as e:
                print(f"\nError: {e}")
                self.logger.log(LogEntry(actor="agent", message=f"[ERROR] {str(e)}"))


def main():
    """Entry point"""
    agent = InventoryAgent()
    agent.run()


if __name__ == "__main__":
    main()
