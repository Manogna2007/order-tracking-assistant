import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

import os

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

# Create Gemini client
client = genai.Client(api_key=api_key)
orders = {
    "A123": {
        "status": "Shipped",
        "location": "Hyderabad",
        "estimated_delivery": "15 December"
    },

    "A124": {
        "status": "Delivered",
        "location": "Chennai",
        "estimated_delivery": "10 December"
    },

    "A125": {
        "status": "Processing",
        "location": "Bangalore",
        "estimated_delivery": "18 December"
    },

    "A126": {
        "status": "Out for Delivery",
        "location": "Mumbai",
        "estimated_delivery": "12 December"
    },

    "A127": {
        "status": "Shipped",
        "location": "Delhi",
        "estimated_delivery": "16 December"
    },

    "A128": {
        "status": "Cancelled",
        "location": "Pune",
        "estimated_delivery": "Not applicable"
    }
}

def lookup_order_status(order_id : str)->dict:
    if order_id in orders:
        return orders[order_id]
    return {"error" : "not found"}

#testing the function
'''print("testing function with known order")
print(lookup_order_status("A123"))
print("testing function with unknown order")
print(lookup_order_status("A200"))'''

def classify_ticket_category(text: str) -> str:
    text = text.lower()

    billing_keywords = ["charged", "payment", "refund", "billing", "money"]
    shipping_keywords = ["delivery", "shipped", "package", "order", "tracking", "arrived"]
    bug_keywords = ["crash", "error", "bug", "login", "website", "app"]

    if any(word in text for word in billing_keywords):
        return "billing"

    elif any(word in text for word in shipping_keywords):
        return "shipping"

    elif any(word in text for word in bug_keywords):
        return "bug"

    else:
        return "other"

def check_refund_eligibility(order_id: str) -> dict:
    if order_id not in orders:
        return {"error": "Order not found"}

    order = orders[order_id]
    status = order["status"]

    if status in ["Delivered", "Cancelled"]:
        return {
            "order_id": order_id,
            "eligible": True,
            "reason": "Order is delivered or cancelled."
        }

    else:
        return {
            "order_id": order_id,
            "eligible": False,
            "reason": "Refund is not eligible at the current order status."
        }




# Define the tool schema


# Tool 1: Check order status
lookup_order_declaration = types.FunctionDeclaration(
    name="lookup_order_status",
    description="Look up the current shipping status and estimated delivery of an order using its order ID.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The unique ID of the order."
            }
        },
        "required": ["order_id"]
    }
)

# Tool 2: Classify customer complaint
classify_ticket_declaration = types.FunctionDeclaration(
    name="classify_ticket_category",
    description="Classify a customer support ticket into billing, shipping, bug, or other based on its text.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "text": {
                "type": "string",
                "description": "The subject and body of the customer complaint."
            }
        },
        "required": ["text"]
    }
)

# Tool 3: Check refund eligibility
refund_eligibility_declaration = types.FunctionDeclaration(
    name="check_refund_eligibility",
    description="Check whether an order is eligible for a refund using its order ID.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The unique ID of the order."
            }
        },
        "required": ["order_id"]
    }
)

# Combine all three functions into one Gemini tool
support_tools = types.Tool(
    function_declarations=[
        lookup_order_declaration,
        classify_ticket_declaration,
        refund_eligibility_declaration
    ]
)

SYSTEM_PROMPT = """
You are a customer support ticket triage agent.

Your responsibilities are:

1. Read the customer's support ticket carefully.
2. Classify the ticket into one of these categories:
   billing, shipping, bug, or other.
3. Use the available tools whenever necessary.
4. If a ticket involves an order, use lookup_order_status
   to check the order details.
5. If a customer requests a refund, always check the
   order status and refund eligibility before replying.
6. Never invent order details or refund information.
7. Never promise a refund if the order is not eligible.
8. If the order ID is missing, ask the customer for it.
9. Draft a polite, clear, and helpful response.
10. Do not claim that any action has been completed
    unless a tool result confirms it.

Use the tool results as the source of truth.
"""


# Maximum number of tool-calling rounds
MAX_TOOL_ROUNDS = 5

# Load tickets from JSON file
with open("tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

    # Process each ticket one by one
    for ticket in tickets:

        ticket_id = ticket["ticket_id"]
        subject = ticket["subject"]
        body = ticket["body"]
        customer_email = ticket["customer_email"]
        order_id = ticket["order_id"]

        print(f"\n\nProcessing Ticket: {ticket_id}")

        # Create a prompt for the current ticket
        user_prompt = f"""
        Customer Support Ticket:

        Ticket ID: {ticket_id}
        Customer Email: {customer_email}
        Subject: {subject}
        Complaint: {body}
        Order ID: {order_id}

        Please analyze this ticket, classify it, use the necessary tools,
        and draft a helpful response to the customer.
        """

        # Create conversation history for the current ticket
        chat_history = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_prompt)]
            )
        ]
                # Track tools used for this ticket
        tools_called = []
        ticket_category = "Not classified"
        # Multi-turn tool calling loop
        for round_num in range(MAX_TOOL_ROUNDS):

            print(f"\nTool Calling Round: {round_num + 1}")

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=chat_history,
                config=types.GenerateContentConfig(
                    tools=[support_tools],
                    system_instruction=SYSTEM_PROMPT
                )
            )

            # Store Gemini's response in conversation history
            model_response = response.candidates[0].content
            chat_history.append(model_response)

            # Check whether Gemini requested any tools
            if not response.function_calls:
                print("\nFinal Gemini Response:")
                print(response.text)
                break

            # Store all tool results for this round
            function_response_parts = []

            # Execute every requested function
            for function_call in response.function_calls:

                function_name = function_call.name
                tools_called.append(function_name)
                arguments = function_call.args

                print(f"\nCalling Tool: {function_name}")
                print("Arguments:", arguments)

                if function_name == "lookup_order_status":
                    result = lookup_order_status(**arguments)

                elif function_name == "classify_ticket_category":
                    result = classify_ticket_category(**arguments)
                    ticket_category = result  # Store the ticket category for later use

                elif function_name == "check_refund_eligibility":
                    result = check_refund_eligibility(**arguments)

                else:
                    result = {"error": "Unknown function requested"}

                print("Tool Result:", result)

                # Package the Python function result for Gemini
                function_response_part = types.Part.from_function_response(
                    name=function_name,
                    response={"result": result}
                )

                function_response_parts.append(function_response_part)

            # Send all tool results back to Gemini together
            chat_history.append(
                types.Content(
                    role="user",
                    parts=function_response_parts
                )
            )

        else:
            print("\nMaximum tool-calling rounds reached.")
            print("The agent stopped to prevent an endless loop.")
            print("\n----- Ticket Summary -----")
        print("Ticket ID:", ticket_id)
        print("Category:", ticket_category)
        print("Tools Used:", tools_called)
        print("--------------------------")




