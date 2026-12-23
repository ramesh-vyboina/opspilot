from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelFallbackMiddleware,
    ModelRetryMiddleware,
    ToolRetryMiddleware,
)
from langchain.messages import AIMessage, ToolMessage

from limit_demo import ScriptedModel
from tools.tool import make_flaky_lookup


def main():
    flaky_lookup = make_flaky_lookup()
    model = ScriptedModel(messages=iter([
        AIMessage(content="", tool_calls=[{
            "name": "flaky_lookup",
            "args": {"ticket_id": "TKT-88"},
            "id": "ticket-1",
        }]),
        AIMessage(content="TKT-88 is waiting on customer."),
    ]))
    agent = create_agent(
        model=model,
        tools=[flaky_lookup],
        middleware=[
            ToolRetryMiddleware(
                tools=[flaky_lookup],
                max_retries=1,
                initial_delay=0,
                jitter=False,
                retry_on=(TimeoutError,),
                on_failure="error",
            ),
        ],
    )
    result = agent.invoke({
        "messages": [{"role": "user", "content": "What is the status of TKT-88?"}],
    })
    for message in result["messages"]:
        if isinstance(message, ToolMessage):
            print(f"{message.tool_call_id} {message.status}: {message.text}")
    print(result["messages"][-1].text)


class OfflineProvider(ScriptedModel):
    def _generate(self, *args, **kwargs):
        print("Primary provider timed out")
        raise TimeoutError("Simulated provider outage")


def demo_model_outage(on_failure="error", *, backup=None):
    if backup is None:
        backup = ScriptedModel(messages=iter([AIMessage(content="Backup reply.")]))

    agent = create_agent(
        model=OfflineProvider(messages=iter(())),
        middleware=[
            ModelFallbackMiddleware(backup, fallback_on=(TimeoutError,)),
            ModelRetryMiddleware(
                max_retries=1,
                initial_delay=0,
                jitter=False,
                retry_on=(TimeoutError,),
                on_failure=on_failure,
            ),
        ],
    )
    result = agent.invoke({
        "messages": [{"role": "user", "content": "Are you online?"}],
    })
    print(result["messages"][-1].text)


if __name__ == "__main__":
    print("--- tool retry ---")
    main()
    for mode in ("error", "continue"):
        print(f"\n--- model outage, on_failure={mode} ---")
        demo_model_outage(mode)
