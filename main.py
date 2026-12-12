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


# Define the tool schema

function_declaration = types.FunctionDeclaration(
    name="lookup_order_status",

    description="Look up the current shipping status of an order by its ID.",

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

# Create the tool
order_tool = types.Tool(
    function_declarations=[function_declaration]
)


# Send a request to Gemini

user_prompt = input("Ask about your order: ")

response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents=user_prompt,
    config=types.GenerateContentConfig(
        tools=[order_tool]
    )
)

# Print the raw response
'''print("\nRaw Gemini Response:")
print(response)

# Check whether Gemini requested a function call
print("\nFunction Calls:")
print(response.function_calls)'''



# Get the function call from Gemini

if response.function_calls:
    function_call = response.function_calls[0]

    function_name = function_call.name
    arguments = function_call.args

    if function_name == "lookup_order_status":
        result = lookup_order_status(**arguments)

        print("\nTool Execution Result:")
        print(result)

        # STEP 7 STARTS HERE
        print("\nSending result back to Gemini...")

        function_response_part = types.Part.from_function_response(
            name=function_name,
            response={"result": result}
        )

        final_response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=[
                user_prompt,
                response.candidates[0].content,
                types.Content(
                    role="tool",
                    parts=[function_response_part]
                )
            ],
            config=types.GenerateContentConfig(
                tools=[order_tool]
            )
        )

        print("\nFinal Gemini Response:")
        print(final_response.text)

    else:
        print("Unknown function requested by Gemini.")

else:
    print("Gemini did not request a function call.")