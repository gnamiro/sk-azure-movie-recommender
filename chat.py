# chat.py
import os
import asyncio
from dotenv import load_dotenv, find_dotenv

from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.functions import KernelArguments
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, AzureChatPromptExecutionSettings
from semantic_kernel.connectors.ai.function_choice_behavior import FunctionChoiceBehavior

from plugins.movie_plugin import MoviePlugin


SYSTEM = (
    "You are a movie expert. Your name is Naeim. "
    "You give clear, practical recommendations and explain why each movie fits the user's mood. "
    "Be spoiler-free."
)

async def main():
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
        service_id="chat",
    )

    # IMPORTANT:
    # - Some newer/reasoning deployments require `max_completion_tokens` (not max_tokens).
    # - Some deployments don’t allow temperature changes (you can omit it).
    # Azure model parameter support varies by model/version. :contentReference[oaicite:3]{index=3}
    settings = AzureChatPromptExecutionSettings(
        service_id="chat",
        max_completion_tokens=12000,
    )

    # Let the model choose tools (plugin functions) automatically.
    # Function choice behaviors control which functions are advertised and how they’re selected. :contentReference[oaicite:4]{index=4}
    settings.function_choice_behavior = FunctionChoiceBehavior.Auto()

    agent = ChatCompletionAgent(
        service=service,
        name="Naeim",
        instructions=SYSTEM,
        plugins=[MoviePlugin()],
        arguments=KernelArguments(settings=settings),
    )

    user_input = "I want a movie for tonight with a smart plot and a satisfying ending. Not too dark."
    response_item = await agent.get_response(messages=user_input)

    # AgentResponseItem contains a ChatMessageContent (shape can vary by SK version).
    msg = getattr(response_item, "message", None)
    if msg is not None:
        print(msg.content)
    else:
        # fallback
        print(getattr(response_item, "content", response_item))

if __name__ == "__main__":
    asyncio.run(main())
