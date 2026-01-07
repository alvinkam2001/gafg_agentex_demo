"""
Friendly Advice Agent - A simple conversational agent that gives helpful advice.

This agent uses a sync pattern for simple multi-turn conversations with
hardcoded responses. It includes SGP tracing for observability.
"""
import os
from typing import AsyncGenerator, Union
from pathlib import Path

from agentex.lib import adk
from agentex.lib.sdk.fastacp.fastacp import FastACP
from agentex.lib.types.acp import SendMessageParams
from agentex.lib.utils.logging import make_logger
from agentex.lib.core.tracing.tracing_processor_manager import add_tracing_processor_config
from agentex.lib.types.tracing import SGPTracingProcessorConfig
from agentex.types.task_message_update import (
    StreamTaskMessageDelta,
    StreamTaskMessageDone,
    StreamTaskMessageFull,
    TaskMessageUpdate,
)
from agentex.types.text_delta import TextDelta
from agentex.types.task_message_content import TaskMessageContent, TextContent

# Initialize logger
logger = make_logger(__name__)

# Load environment variables from .env file if it exists (for local development)
env_file = Path(__file__).parent / ".env"
if env_file.exists():
    logger.info("Loading environment variables from .env file")
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# Setup SGP tracing if credentials are available
SGP_API_KEY = os.environ.get("SGP_API_KEY", "")
SGP_ACCOUNT_ID = os.environ.get("SGP_ACCOUNT_ID", "")

if SGP_API_KEY and SGP_ACCOUNT_ID:
    add_tracing_processor_config(
        SGPTracingProcessorConfig(
            sgp_api_key=SGP_API_KEY,
            sgp_account_id=SGP_ACCOUNT_ID,
        )
    )
    logger.info(f"SGP tracing enabled for account {SGP_ACCOUNT_ID}")
else:
    logger.warning("SGP tracing disabled (missing SGP_API_KEY or SGP_ACCOUNT_ID)")

# Create an ACP server with sync type for simple conversations
acp = FastACP.create(
    acp_type="sync",
)


# Simple advice agent without LLM dependencies
# This agent provides basic conversational responses


@acp.on_message_send
async def handle_message_send(
    params: SendMessageParams
) -> Union[TaskMessageContent, AsyncGenerator[TaskMessageUpdate, None]]:
    """
    Handle incoming messages and generate friendly advice responses.

    This handler processes user messages and provides simple
    hardcoded responses based on keyword matching.
    """
    # Validate input
    if not params.content:
        return

    if params.content.type != "text":
        yield StreamTaskMessageFull(
            index=0,
            type="full",
            content=TextContent(
                type="text",
                author="agent",
                content="I can only respond to text messages. Please send me a text message with your question!",
            ),
        )
        return

    if params.content.author != "user":
        return

    # Get conversation history for context
    task_messages = await adk.messages.list(task_id=params.task.id)

    # Count previous messages from the user
    user_message_count = sum(
        1 for message in task_messages
        if message.content and message.content.type == "text" and message.content.author == "user"
    )

    # Generate a simple response based on the user's message
    user_text = params.content.content.lower()

    # Simple response logic
    if "hello" in user_text or "hi" in user_text or "hey" in user_text:
        response = "Hello! I'm your friendly advice assistant. How can I help you today? Feel free to ask me about anything that's on your mind."
    elif "how are you" in user_text:
        response = "I'm doing well, thank you for asking! I'm here to help with any questions or advice you might need. What would you like to talk about?"
    elif "advice" in user_text or "help" in user_text or "suggest" in user_text:
        response = "I'd be happy to help! Could you tell me more about what you're looking for advice on? I'm here to listen and provide thoughtful suggestions based on what you share with me."
    elif "thank" in user_text:
        response = "You're very welcome! Is there anything else I can help you with today?"
    elif "bye" in user_text or "goodbye" in user_text:
        response = "Goodbye! It was nice chatting with you. Feel free to come back anytime you need advice or just want to talk. Take care!"
    elif user_message_count == 0:
        response = "Welcome! I'm here to offer friendly advice and support. What's on your mind today?"
    else:
        # Default response for other messages
        response = f"I understand you're asking about: '{params.content.content}'. While I'm a simple advice agent without advanced AI capabilities, I encourage you to think about what feels right for your situation. Sometimes talking through things helps clarify our thoughts. What aspects of this are most important to you?"

    logger.info(f"Processing message #{user_message_count + 1} from user")

    # Stream the response character by character for a more natural feel
    message_index = 0
    for char in response:
        yield StreamTaskMessageDelta(
            type="delta",
            index=message_index,
            delta=TextDelta(
                type="text",
                text_delta=char
            ),
        )

    yield StreamTaskMessageDone(
        type="done",
        index=message_index,
    )