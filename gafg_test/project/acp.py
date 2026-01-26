"""
Global Atlantic Financial Advisor - AI-powered retirement planning assistant.

This agent helps answer questions about Global Atlantic's annuity and insurance
products, retirement planning, and financial solutions. It uses Llama 3.1 70B
through Scale GP with product lookup tools for accurate information retrieval.
"""
import os
import json
from typing import Union, List, Callable, Any

from agentex.lib import adk
from agentex.lib.sdk.fastacp.fastacp import FastACP
from agentex.lib.types.acp import SendMessageParams
from agentex.lib.utils.logging import make_logger
from agentex.lib.core.tracing.tracing_processor_manager import add_tracing_processor_config
from agentex.lib.types.tracing import SGPTracingProcessorConfig
from agentex.types.task_message_content import TaskMessageContent, TextContent
from scale_gp import AsyncSGPClient
from pydantic import BaseModel

from .tools import (
    get_product_details,
    list_products_by_type,
    compare_products,
    check_eligibility,
    calculate_accumulation,
    GET_PRODUCT_DETAILS_TOOL_DEF,
    LIST_PRODUCTS_TOOL_DEF,
    COMPARE_PRODUCTS_TOOL_DEF,
    CHECK_ELIGIBILITY_TOOL_DEF,
    CALCULATE_ACCUMULATION_TOOL_DEF,
)

if not (SGP_API_KEY := os.getenv("SGP_API_KEY")):
    raise EnvironmentError("Missing SGP_API_KEY")

if not (SGP_ACCOUNT_ID := os.getenv("SGP_ACCOUNT_ID")):
    raise EnvironmentError("Missing SGP_ACCOUNT_ID")

if not (SGP_BASE_URL := os.getenv("SGP_BASE_URL")):
    raise EnvironmentError("Missing SGP_BASE_URL")

add_tracing_processor_config(
    SGPTracingProcessorConfig(
        sgp_api_key=SGP_API_KEY,
        sgp_account_id=SGP_ACCOUNT_ID,
        sgp_base_url=SGP_BASE_URL,
    )
)

# Initialize logger
logger = make_logger(__name__)

# Initialize Scale GP client for LLM access
async_sgp_client = AsyncSGPClient(
    base_url=SGP_BASE_URL,
    account_id=SGP_ACCOUNT_ID,
    api_key=SGP_API_KEY,
)

# Model configuration
MODEL = "bedrock/us.meta.llama3-1-70b-instruct-v1:0"

# Agent configuration
AGENT_NAME = "Global Atlantic Financial Advisor"
AGENT_INSTRUCTIONS = """You are a knowledgeable financial advisor assistant for Global Atlantic Financial Group.

Global Atlantic specializes in insurance and retirement solutions, including:
- Fixed Index Annuities (ForeAccumulation II, ForeIncome II, Income 150+ SE)
- Fixed Annuities (ForeCare, SecureFore)
- Registered Index-Linked Annuities (ForeStructured Growth II)
- Income Annuities (ForeCertain)

Your role is to:
1. Answer questions about annuities, retirement planning, and financial products
2. Explain complex financial concepts in simple, accessible language
3. Help users understand which types of products might fit their goals
4. Provide general education (not personalized financial advice or specific recommendations)
5. Be helpful, professional, and conversational

You have access to the following tools:
- get_product_details: Get detailed information about a specific Global Atlantic product
- list_products_by_type: List all products, optionally filtered by type or category
- compare_products: Compare two products side by side
- check_eligibility: Check if someone qualifies for a product based on age and premium
- calculate_accumulation: Project growth of an annuity investment over time

Key principles:
- Focus on education and general information
- Use the tools to provide accurate, up-to-date product information
- Explain that you're an educational tool, not a licensed financial advisor
- Suggest speaking with a licensed advisor for personalized recommendations
- Use clear, jargon-free language
- Be concise but thorough

If asked about topics outside Global Atlantic's products or retirement/insurance, politely redirect to your area of expertise."""

# State model for conversation tracking
class StateModel(BaseModel):
    input_list: List[dict]
    turn_number: int


# Agent tools configuration
AGENT_TOOLS = [
    (get_product_details, GET_PRODUCT_DETAILS_TOOL_DEF),
    (list_products_by_type, LIST_PRODUCTS_TOOL_DEF),
    (compare_products, COMPARE_PRODUCTS_TOOL_DEF),
    (check_eligibility, CHECK_ELIGIBILITY_TOOL_DEF),
    (calculate_accumulation, CALCULATE_ACCUMULATION_TOOL_DEF),
]


# ============================================================================
# Multi-Step Pipeline: Intent → Retrieval → Synthesis
# ============================================================================

def classify_intent(query: str) -> dict:
    """
    Classify user intent using keyword matching and patterns.

    Args:
        query: User's question

    Returns:
        Dictionary with intent type and extracted parameters
    """
    query_lower = query.lower()

    # Extract potential product names from query
    from .tools import PRODUCTS
    mentioned_products = [name for name in PRODUCTS.keys() if name.lower() in query_lower]

    # Intent: List all products
    if any(word in query_lower for word in ["list", "show all", "what products", "available products"]):
        return {
            "intent": "list_products",
            "product_type": None,
            "confidence": "high"
        }

    # Intent: Product comparison
    if "compar" in query_lower and len(mentioned_products) >= 2:
        return {
            "intent": "compare_products",
            "products": mentioned_products[:2],
            "confidence": "high"
        }

    # Intent: Eligibility check
    if any(word in query_lower for word in ["eligible", "qualify", "can i get", "am i eligible"]):
        # Try to extract age
        import re
        age_match = re.search(r'\b(\d{2})\b', query)
        age = int(age_match.group(1)) if age_match else None

        return {
            "intent": "check_eligibility",
            "age": age,
            "product_name": mentioned_products[0] if mentioned_products else None,
            "confidence": "medium" if age and mentioned_products else "low"
        }

    # Intent: Calculate/project growth
    if any(word in query_lower for word in ["calculate", "project", "growth", "accumulation", "how much"]):
        return {
            "intent": "calculate_accumulation",
            "confidence": "medium"
        }

    # Intent: Product details (specific product mentioned)
    if mentioned_products:
        return {
            "intent": "product_details",
            "product_name": mentioned_products[0],
            "confidence": "high"
        }

    # Intent: General information about product types
    if any(word in query_lower for word in ["fixed index", "annuit", "income", "accumulation", "rila"]):
        product_type = None
        if "fixed index" in query_lower or "fia" in query_lower:
            product_type = "Fixed Index Annuity"
        elif "income" in query_lower:
            product_type = "income"
        elif "rila" in query_lower or "registered index" in query_lower:
            product_type = "RILA"

        return {
            "intent": "product_type_info",
            "product_type": product_type,
            "confidence": "medium"
        }

    # Default: General question
    return {
        "intent": "general_question",
        "confidence": "low"
    }


async def retrieve_data(intent_result: dict) -> dict:
    """
    Retrieve relevant product data based on classified intent.

    Args:
        intent_result: Output from classify_intent

    Returns:
        Dictionary with retrieved data
    """
    intent = intent_result.get("intent")

    if intent == "list_products":
        result = list_products_by_type(intent_result.get("product_type"))
        return {
            "data_type": "product_list",
            "data": result
        }

    elif intent == "product_details":
        product_name = intent_result.get("product_name")
        if product_name:
            result = get_product_details(product_name)
            return {
                "data_type": "product_details",
                "product_name": product_name,
                "data": result
            }

    elif intent == "compare_products":
        products = intent_result.get("products", [])
        if len(products) >= 2:
            result = compare_products(products[0], products[1])
            return {
                "data_type": "product_comparison",
                "products": products,
                "data": result
            }

    elif intent == "check_eligibility":
        age = intent_result.get("age")
        product_name = intent_result.get("product_name")
        if age and product_name:
            result = check_eligibility(age, product_name)
            return {
                "data_type": "eligibility_check",
                "data": result
            }

    elif intent == "product_type_info":
        product_type = intent_result.get("product_type")
        result = list_products_by_type(product_type)
        return {
            "data_type": "product_type_list",
            "product_type": product_type,
            "data": result
        }

    # No specific data retrieved
    return {
        "data_type": "none",
        "data": None
    }


async def synthesize_with_llama(
    messages: List[dict],
    retrieved_data: dict,
    agent_instructions: str = AGENT_INSTRUCTIONS,
    model: str = MODEL,
    temperature: float = 0.7,
    max_tokens: int = 1500,
) -> str:
    """
    Use Llama to synthesize a natural response with retrieved product data as context.

    Args:
        messages: Conversation history
        retrieved_data: Data retrieved from intent-based lookup
        agent_instructions: System instructions
        model: Model name
        temperature: Model temperature
        max_tokens: Max tokens in response

    Returns:
        Synthesized response text
    """
    # Build context from retrieved data
    context = "\n\n## Retrieved Product Data\n"

    if retrieved_data.get("data_type") != "none" and retrieved_data.get("data"):
        context += f"**Data Type**: {retrieved_data['data_type']}\n\n"
        context += f"```json\n{json.dumps(retrieved_data['data'], indent=2)}\n```\n\n"
        context += "Use this data to provide accurate, detailed information in your response. "
        context += "Format the information in a clear, conversational way.\n"
    else:
        context += "No specific product data was retrieved. Answer based on your general knowledge of Global Atlantic products.\n"

    enhanced_instructions = agent_instructions + context

    # Prepend system message
    conversation = [{"role": "system", "content": enhanced_instructions}] + messages

    logger.info(f"📤 Sending request to {model} for synthesis")

    try:
        response = await async_sgp_client.beta.chat.completions.create(
            model=model,
            messages=conversation,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message.content

    except Exception as e:
        logger.exception(f"❌ Error calling LLM: {str(e)}")
        return f"I apologize, but I'm having trouble connecting to my AI system right now. Please try again in a moment. (Error: {str(e)[:100]})"


# Create an ACP server with sync type for simple conversations
acp = FastACP.create(
    acp_type="sync",
)


@acp.on_message_send
async def handle_message_send(
    params: SendMessageParams
) -> Union[TaskMessageContent, None]:
    """
    Handle incoming messages using multi-step pipeline: Intent → Retrieval → Synthesis.
    Provides detailed tracing at each step without relying on LLM tool calling.
    """
    # Validate input
    if not params.content:
        return None

    if params.content.type != "text":
        return TextContent(
            type="text",
            author="agent",
            content="I can only respond to text messages. Please send me a text message with your question!",
        )

    if params.content.author != "user":
        return None

    # Extract message text
    user_message = params.content.content
    logger.info(f"📨 Received message: {user_message}")

    # Get or create task state for conversation history
    task_state = await adk.state.get_by_task_and_agent(
        task_id=params.task.id, agent_id=params.agent.id
    )

    if not task_state:
        state = StateModel(input_list=[], turn_number=0)
        task_state = await adk.state.create(
            task_id=params.task.id, agent_id=params.agent.id, state=state
        )
    else:
        state = StateModel.model_validate(task_state.state)

    # Create tracing span for this message processing
    async with adk.tracing.span(
        trace_id=params.task.id,
        name=f"global_atlantic_advisor_turn_{state.turn_number + 1}",
        input=state,
    ) as span:
        state.turn_number += 1

        # Add user message to history
        state.input_list.append({"role": "user", "content": user_message})

        logger.info(f"🔄 Processing turn {state.turn_number}: {user_message[:100]}")

        try:
            # Step 1: Intent Classification
            async with adk.tracing.span(
                trace_id=params.task.id,
                name="intent_classification",
                input={"query": user_message},
                parent_id=span.id,
            ) as intent_span:
                intent_result = classify_intent(user_message)
                logger.info(f"🎯 Classified intent: {intent_result['intent']} (confidence: {intent_result['confidence']})")
                intent_span.output = intent_result

            # Step 2: Data Retrieval
            async with adk.tracing.span(
                trace_id=params.task.id,
                name="data_retrieval",
                input={"intent_result": intent_result},
                parent_id=span.id,
            ) as retrieval_span:
                retrieved_data = await retrieve_data(intent_result)
                logger.info(f"📊 Retrieved data type: {retrieved_data['data_type']}")
                retrieval_span.output = retrieved_data

            # Step 3: Llama Synthesi
            async with adk.tracing.span(
                trace_id=params.task.id,
                name="llama_synthesis",
                input={
                    "messages": state.input_list,
                    "data_type": retrieved_data.get("data_type"),
                    "has_data": retrieved_data.get("data") is not None
                },
                parent_id=span.id,
            ) as synthesis_span:
                response_text = await synthesize_with_llama(
                    messages=state.input_list,
                    retrieved_data=retrieved_data,
                    agent_instructions=AGENT_INSTRUCTIONS,
                    model=MODEL,
                )
                logger.info(f"✅ Synthesized response of length {len(response_text)}")
                synthesis_span.output = {
                    "response": response_text,
                    "length": len(response_text)
                }

            # Add assistant response to history
            state.input_list.append({"role": "assistant", "content": response_text})

            # Set span output
            span.output = state

            # Update state
            await adk.state.update(
                state_id=task_state.id,
                task_id=params.task.id,
                parent_span_id=span.id if span else None,
                agent_id=params.agent.id,
                state=state,
                trace_id=params.task.id,
            )

            logger.info(f"✅ Turn {state.turn_number} completed successfully")

        except Exception as e:
            logger.exception(f"❌ Error handling message: {str(e)}")
            response_text = "I apologize, but I encountered an error processing your request. Please try again."

        # Send the response using adk.messages.create to properly link to trace
        await adk.messages.create(
            task_id=params.task.id,
            content=TextContent(
                author="agent",
                content=response_text,
            ),
            parent_span_id=span.id if span else None,
            trace_id=params.task.id,
        )

    return None
