# Order Tracking Assistant using Gemini Function Calling

A Python-based order tracking assistant built using Google's Gemini API. This project demonstrates how an LLM can use function calling to retrieve order information through a Python function.

## Features
- Gemini API integration using the `google-genai` library.
- Function declaration using a JSON schema.
- Python function to look up order details.
- Dynamic user input through the terminal.
- Handles both existing and unknown order IDs.
- Generates natural-language responses using Gemini.

## How It Works
1. The user enters an order-related query.
2. Gemini identifies whether the `lookup_order_status` function is required.
3. Python executes the function using the requested order ID.
4. The function result is sent back to Gemini.
5. Gemini generates a natural-language response.

## Technologies Used
- Python
- Google Gemini API
- Google GenAI SDK
- python-dotenv

## Setup and Usage

1. Clone this repository.
2. Install the dependencies:

   `pip install -r requirements.txt`

3. Create a `.env` file in the project folder and add your API key:

   `GEMINI_API_KEY=your_api_key_here`

4. Run the application:

   `python main.py`

## Note
This project uses mock order data for demonstration purposes. Gemini API availability may affect the final response generation.
