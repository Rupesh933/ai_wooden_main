from django.conf import settings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from .langchain_tools import get_order_details, get_refund_history, check_delivery_status, search_knowledge_base
from .agents import SUPPORT_SYSTEM_PROMPT
from langgraph.checkpoint.memory import InMemorySaver
from .models import Conversation, AgentLog
from langchain.agents.middleware import wrap_tool_call


llm = ChatGoogleGenerativeAI(
    model = settings.GEMINI_MODEL,
    api_key = settings.GEMINI_API_KEY
)

SUPPORT_TOOLS = [get_order_details, get_refund_history, check_delivery_status, search_knowledge_base]

checkpointer = InMemorySaver()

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

    @wrap_tool_call
    def log_tool_calls_middleware(request, handler):
        # Before tool execution
        print("About to call a tool")
        print("request ==>> ", request)
        tool_name = request.tool_call["name"]
        tool_args = request.tool_call["args"]

        print("tool_name ==> ", tool_name)
        print("tool_args ==> ", tool_args)

        AgentLog.objects.create(
                        conversation=conv,
                        event_type="tool_call",
                        message=f"Calling tool {tool_name} with {tool_args or {}}",
                    )

        result = handler(request)  # this is where the tools are being executed

        # After tool execution
        print("Tool call finished")
        print("result ===>> ", result)

        AgentLog.objects.create(
                        conversation=conv,
                        event_type="tool_result",
                        message=f"{tool_name} returned: {str(result)[:200]}",
                    )
        return result

    support_agent = create_agent(
        model = llm,
        tools = SUPPORT_TOOLS,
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

    final_reply = result["messages"][-1].content

    # Save final reply
    AgentLog.objects.create(conversation=conv,event_type="final",message=final_reply,)

    return final_reply

