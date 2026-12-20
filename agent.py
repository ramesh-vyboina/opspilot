from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
    )
from dotenv import load_dotenv
from langchain_claude_cli import ChatClaudeCli
from tools.tool import lookup_ticket
from langchain_core.language_models.chat_models import BaseChatModel
from tools.tool import (
    lookup_orders,
    lookup_ticket
)
load_dotenv()
from middleware.hook_trace import HookTrace
from middleware.model_timing import log_model_latency
    
    




def make_agent(model: str | BaseChatModel):
    return create_agent(
        model=model,
        tools=[lookup_orders, lookup_ticket],
        checkpointer= InMemorySaver(),
        middleware=[HookTrace(),log_model_latency],
        system_prompt= """
        "You are OpsPilot. Use the order lookup tool for order and tickets status. "
        "Ask for an order ID if none is available in this conversation."
        Ask for an ticket ID if none is available in this conversation.
        """
    )


def run_turn(agent, thread_id: str, prompt: str):
    result = agent.invoke(
        {"messages": [HumanMessage(content=prompt)]},
        config={"configurable": {"thread_id": thread_id}},
    )
    print(f"\n[{thread_id}] {prompt}")
    for message in result["messages"]:
        if isinstance(message, AIMessage) and message.tool_calls:
            for call in message.tool_calls:
                print(f"  Call {call['name']} {call['args']} [{call['id']}]")
        elif isinstance(message, ToolMessage):
            print(f" Tool Result: [TOOL_CALL_ID] {message.tool_call_id} : {message.text}")
        else:
            print(f"{message.type}: {message.text}")



def main():

    #model = "google_genai:gemini-3.8-flash"
    model = ChatClaudeCli(model="claude-sonnet-4-6")
    agent = make_agent(model)
    prompts = [
        "What's the status of ORD-1042?",
    ]
    for prompt in prompts:
        run_turn(agent, thread_id="support_a", prompt=prompt)
    
    
    


if __name__ == "__main__":
    main()