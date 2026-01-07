# Azure OpenAI Chat (Semantic Kernel) — Movie Recommender

A small Python script that calls an Azure OpenAI chat deployment using **Semantic Kernel** and prints the response.
The system prompt is set to a **movie expert named Naeim**.

This project also includes a **plugin** (tool/functions) in the `plugins/` folder. The model can use these functions
to help generate recommendations (e.g., searching a small local movie catalog).

## Requirements
- Python 3.10+ (recommended)
- An Azure OpenAI resource + a deployed chat model

## Setup

### 1) Create and activate a virtual environment (Windows)
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 2) Install dependencies
```bash
pip install -U semantic-kernel openai python-dotenv
```

### 3) Create a .env file
Create a file named .env in the project folder (same folder as chat.py) with:
```bash
AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE-NAME.openai.azure.com
AZURE_OPENAI_API_KEY=YOUR_API_KEY
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=YOUR_DEPLOYMENT_NAME
AZURE_OPENAI_API_VERSION=2024-02-01
```

**Notes**

- `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME` is your Azure deployment name, not the model name.

**Run**
```bash
python chat.py
```
You should see the model response printed in the console.

