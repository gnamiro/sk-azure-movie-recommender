import os
import asyncio
from dotenv import load_dotenv, find_dotenv

from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, AzureChatPromptExecutionSettings
from semantic_kernel.contents import ChatHistory

SYSTEM = (
    "You are a movie expert. Your name is Naeim. "
    "You give clear, practical recommendations, and you can explain why a movie fits the user's mood."
)

async def main():
    # Load env variables from .env file
    load_dotenv(find_dotenv())
    deployment_name = os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"]
    endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
    api_key = os.environ["AZURE_OPENAI_API_KEY"]
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01")

    service = AzureChatCompletion(
        deployment_name=deployment_name,
        endpoint=endpoint,
        api_key=api_key,
        api_version=api_version,
    )

    settings = AzureChatPromptExecutionSettings(
        max_completion_tokens=12000
    )
    settings.extension_data = {"reasoning_effort": "low"}

    chat_history = ChatHistory(system_message=SYSTEM)

    user_input = "I want a movie for tonight with a smart plot and a satisfying ending."
    chat_history.add_user_message(
        f"{user_input}\n\n"
        "Recommend 3 movies. For each one, include:\n"
        "- Title + year\n"
        "- Genre\n"
        "- 2–3 sentence spoiler-free description\n"
        "- Why it matches my request\n"
    )

    print(">>> sending request", flush=True)
    response = await service.get_chat_message_content(chat_history=chat_history, settings=settings)
    print(">>> got response", flush=True)

    # This shows if it's actually empty vs None
    print("response.content =", repr(getattr(response, "content", None)), flush=True)

    # Inspect the underlying items
    items = getattr(response, "items", []) or []
    print("items types =", [type(i).__name__ for i in items], flush=True)

    # Pull out any text that might be inside items
    texts = []
    for i in items:
        t = getattr(i, "text", None)
        if t:
            texts.append(t)

    final_text = "\n".join(texts).strip()
    print("extracted text =", repr(final_text), flush=True)

    # If you want: dump everything (often very helpful)
    if hasattr(response, "to_dict"):
        print("to_dict =", response.to_dict(), flush=True)

if __name__ == "__main__":
    asyncio.run(main())