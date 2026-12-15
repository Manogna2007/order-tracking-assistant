# AI-Powered Order Tracking & Customer Support Assistant

An AI-powered customer support project built using Python and Google's Gemini API. This project demonstrates **AI Function Calling**, allowing Gemini to interact with Python functions to retrieve information and handle customer support queries.

## Project Overview

This project is developed in two stages:

### Week 1: Order Tracking Assistant

A simple AI-powered order tracking assistant that:
- Accepts customer queries about their orders.
- Uses Gemini Function Calling to identify when order information is needed.
- Calls a Python function to retrieve order status.
- Returns shipping status, location, and estimated delivery date.

### Week 2: Customer Support Triage Agent

An extension of the Week 1 project that processes multiple customer support tickets using an AI agent.

Features:
- Reads customer support tickets from a JSON file.
- Classifies tickets into billing, shipping, bug, or other categories.
- Looks up order information when required.
- Checks refund eligibility using predefined rules.
- Uses multi-turn function calling to handle multiple tool interactions.
- Generates polite and helpful responses to customer queries.
- Implements a maximum tool-calling limit to prevent endless loops.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI Python SDK
- JSON
- Function Calling

## Project Structure

```text
order-tracking-assistant/
│
├── main.py
├── tickets.json
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

## Setup and Installation

1. Clone the repository:

```bash
git clone https://github.com/Manogna2007/order-tracking-assistant.git
```

2. Navigate to the project directory:

```bash
cd order-tracking-assistant
```

3. Create and activate a virtual environment:

```bash
python -m venv venv
```

4. Install the required dependencies:

```bash
pip install -r requirements.txt
```

5. Create a `.env` file and add your Gemini API key:

```text
GEMINI_API_KEY=your_api_key_here
```

6. Run the project:

```bash
python main.py
```

## Learning Outcomes

- Understanding AI Function Calling.
- Connecting Python functions with Gemini.
- Implementing multi-turn tool interactions.
- Processing structured data using JSON.
- Building an AI-powered customer support workflow.

## Security

The API key is stored in an environment file and excluded from version control using `.gitignore`.
