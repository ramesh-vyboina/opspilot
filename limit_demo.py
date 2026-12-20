from itertools import count

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware,ToolCallLimitMiddleware
from langchain.messages import AIMessage, ToolMessage
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel

from tools.tool import (
    lookup_ticket,
    lookup_orders)


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def repeat_lookup():
    for call_number in count(1):
        print(f"Model request {call_number}: lookup_ticket")
        yield AIMessage(
            content="",
            tool_calls=[{
                "name": "lookup_ticket",
                "args": {"ticket_id": "TKT-88"},
                "id": f"ticket-{call_number}",
            }],
        )


"""GRAPH RECURSION LIMIT DEMO"""

def main():
    agent = create_agent(
        model=ScriptedModel(messages=repeat_lookup()),
        tools=[lookup_ticket, lookup_orders],

    )
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "What is the status of TKT-88?"}]},
        config={"recursion_limit": 20},
    )
    for message in result["messages"]:
        if isinstance(message, ToolMessage):
            print(f"{message.tool_call_id}: {message.text}")
    print(result["messages"][-1].text)



###############LIMIT RECURSION DEMO#########################
"""

def main():
    agent = create_agent(
        model=ScriptedModel(messages=repeat_lookup()),
        tools=[lookup_ticket, lookup_orders],
        middleware=[
            ModelCallLimitMiddleware(run_limit=2, exit_behavior="end"),
            ToolCallLimitMiddleware(tool_name="lookup_ticket", run_limit=1, exit_behavior="continue"),
        ],
    )
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "What is the status of TKT-88?"}]},
        config={"recursion_limit": 20},
    )
    for message in result["messages"]:
        if isinstance(message, ToolMessage):
            print(f"{message.tool_call_id}: {message.text}")
    print(result["messages"][-1].text)
"""
########################
if __name__ == "__main__":
    main()