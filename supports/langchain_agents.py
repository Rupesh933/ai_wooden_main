from django.conf import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from .langchain_tools import get_order_details, get_refund_history, check_delivery_status, search_knowledge_base, get_customer_risk_profile
from .agents import SUPPORT_SYSTEM_PROMPT, MANAGER_SYSTEM_PROMPT, RISK_SYSTEM_PROMPT
from langgraph.checkpoint.memory import InMemorySaver
from .models import Conversation, AgentLog
from langchain.agents.middleware import wrap_tool_call
from .event_queue import publish, DONE
from langchain.tools import tool


llm = ChatGoogleGenerativeAI(
    model = settings.GEMINI_MODEL,
    api_key = settings.GEMINI_API_KEY
)

SUPPORT_TOOLS = [get_order_details, get_refund_history, check_delivery_status, search_knowledge_base]

checkpointer = InMemorySaver()


def _extract_text_content(content):
    """Extract plain text from LangChain/Gemini message content (string or block list)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                if (block.get("type") == "text" or "type" not in block) and isinstance(block.get("text"), str):
                    parts.append(block["text"])
        return "".join(parts)
    if isinstance(content, dict) and isinstance(content.get("text"), str):
        return content["text"]
    if content is None:
        return ""
    return str(content)

# @wrap_tool_call
# def log_tool_calls_middleware(request, handler):
#     # Before tool execution
#     print("About to call a tool")
#     print("request ==>> ", request)
#     tool_name = request.tool_name["name"]
#     tool_args = request.tool_call["args"]

#     print("tool_name ==> ", tool_name)
#     print("tool_args ==> ", tool_args)

#     result = handler(request)  # this is where the tools are being executed

#     # After tool execution
#     print("Tool call finished")
#     return result

# support_agent = create_agent(
#     model = llm,
#     tools = SUPPORT_TOOLS,
#     system_prompt=SUPPORT_SYSTEM_PROMPT,
#     checkpointer=checkpointer,    # provide conversation history
#     middleware=[log_tool_calls_middleware]
# )


def run_support_agent_langchain(conversation_id, user_message, order_id, user_id):
    conv = Conversation.objects.get(id=conversation_id) # take conversation object from database
    
    config = {"configurable": {"thread_id": str(conversation_id)}}

    contexual_message = f"[Context: This conversation is about Order #{order_id}, user: {user_id}] {user_message}"

    @tool
    def escalate_to_manager(case_summary: str) -> dict:
        """
        Escalate the case to the manager for a refund decision. Use this when the customer requests a refund or compensation. Prepare a detailed case summary including order details, refund history and customer complaint before escalating.
        """
        return run_manager_agent_langchain(case_summary, conversation_id)

    @wrap_tool_call
    def log_tool_calls_middleware(request, handler):
        # Before tool execution
        print("About to call a tool")
        print("request ==>> ", request)
        tool_name = request.tool_call["name"]
        tool_args = request.tool_call["args"]

        print("tool_name ==> ", tool_name)
        print("tool_args ==> ", tool_args)

        event = {"type": "tool_call", "message": f"Calling tool {tool_name} with {tool_args or {}}",}
        publish(conversation_id, event)

        AgentLog.objects.create(
                        conversation=conv,
                        event_type="tool_call",
                        message=f"Calling tool {tool_name} with {tool_args or {}}",
                    )

        result = handler(request)  # this is where the tools are being executed

        # After tool execution
        print("Tool call finished")
        print("result ===>> ", result)

        tool_result_text = _extract_text_content(result.content)
        event = {"type": "tool_result", "message": f"{tool_name} returned: {tool_result_text[:200]}"}
        publish(conversation_id, event)
        

        AgentLog.objects.create(
                    conversation=conv,
                    event_type="tool_result",
                    message=f"{tool_name} returned: {tool_result_text[:200]}",
                    )
        return result

    support_agent = create_agent(
        model = llm,
        tools = SUPPORT_TOOLS + [escalate_to_manager],
        system_prompt=SUPPORT_SYSTEM_PROMPT,
        checkpointer=checkpointer,    # provide conversation history
        middleware=[log_tool_calls_middleware]
    )

    result = support_agent.invoke(
        {"messages": [{"role": "user", "content": contexual_message}]},
        config=config,
    )

    # print("result ===>> ", result)
    # print("result ===>> ", result['messages'][-1].content)

    final_reply = _extract_text_content(result["messages"][-1].content) or "Sorry, I could not generate a reply."

    event = {"type": "final", "message": final_reply}
    publish(conversation_id, event)

    publish(conversation_id, DONE)

    # Save final reply
    AgentLog.objects.create(conversation=conv, event_type="final", message=final_reply)

    return final_reply


def run_manager_agent_langchain(case_summary, conversation_id):
    conv = Conversation.objects.get(id=conversation_id)

    # Define a tool for the manager agent to assess fraud risk
    @tool
    def access_fraud_risk(user_id: int) -> dict:
        """Consult the risk agent to assess fraud risk for the current customer. Use this when the customer has 3 or more refund requests, or the request looks suspicious. No arguments needed."""
        return run_risk_agent_langchain(user_id, conversation_id)
    
    event = {"type": "manager", "message": f"Case received for review: {case_summary[:200]}",}
    publish(conversation_id, event)

    AgentLog.objects.create(conversation=conv, event_type="manager", message=f"Case received for review: {case_summary[:200]}")

    # middleware
    @wrap_tool_call
    def log_manager_tool_calls_middleware(request, handler):
        # before executing the tool
        AgentLog.objects.create(
                        conversation=conv,
                        event_type="manager",
                        # message=f"Decision: {decision[:500]}",
                        message="Consulting risk agent for possible fraud because the manager's decision was ESCALATE_TO_RISK.",
                    )
                    # publish(conversation_id, {"type": "manager", "message": f"Decision: {decision[:500]}"})
        publish(conversation_id, {"type": "manager", "message": "Consulting risk agent for fraud assessment."})

        result = handler(request) # tool will be executed here

        # after executing the tool
        return result


    manager_agent = create_agent(
        model=llm,
        system_prompt=MANAGER_SYSTEM_PROMPT,
        tools=[access_fraud_risk], 
        middleware=[log_manager_tool_calls_middleware],
    )

    result = manager_agent.invoke({
        "messages": [{"role": "user", "content": case_summary}]
    })

    decision = _extract_text_content(result["messages"][-1].content)
    print("decision ===>> ", decision)

    AgentLog.objects.create(
                    conversation=conv,
                    event_type="manager",
                    message=f"Decision: {decision[:500]}",
                )
    publish(conversation_id, {"type": "manager", "message": f"Decision: {decision[:500]}"})

    return decision

def run_risk_agent_langchain(user_id, conversation_id):
    conv = Conversation.objects.get(id=conversation_id)

    event = {"type": "risk", "message": f"Starting risk assessment for user {user_id}."}
    publish(conversation_id, event)

    AgentLog.objects.create(
                conversation=conv,
                event_type="risk",
                message=f"Starting risk assessment for user {user_id}.",
            )

    # middleware
    @wrap_tool_call
    def log_risk_tool_calls_middleware(request, handler):
        tool_name = request.tool_call["name"]
        AgentLog.objects.create(
                            conversation=conv,
                            event_type="risk",
                            message="Calling {tool_name} to get customer risk profile.",
                        )
        publish(conversation_id, {"type": "risk", "message": f"Calling {tool_name} to get customer risk profile."})
        result = handler(request)

        return result
    
    risk_agent = create_agent(
        model=llm,
        system_prompt=RISK_SYSTEM_PROMPT,
        tools=[get_customer_risk_profile]
    )

    result = risk_agent.invoke({
        "messages": [{"role": "user", "content": f"Please assess the fraud risk for user ID {user_id}. Use your tool to get their profile and return a verdict."}]
    })

    verdict = result["messages"][-1].content
    print("verdict ==> ", verdict)

    publish(conversation_id, {"type": "risk", "message": f"Risk verdict: {verdict[:500]}"})
    AgentLog.objects.create(
            conversation=conv,
            event_type="risk",
            message=f"Risk verdict: {verdict[:500]}",
        )
    
    return verdict