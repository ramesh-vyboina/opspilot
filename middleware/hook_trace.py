from langchain.agents.middleware import AgentMiddleware


class HookTrace(AgentMiddleware):

    def before_agent(self, state, runtime):
        print("before_agent")
    def before_model(self, state, runtime):
        print("Before Model")
    def wrap_model_call(self, request, handler):
        print("model: enter")
        try:
            return handler(request)
        finally:
            print("model: exit")
    def after_model(self, state, runtime):
        print("after_model")

    def wrap_tool_call(self, request, handler):
        name = request.tool_call["name"]
        print(f"tool: enter {name}")
        try:
            return handler(request)
        finally:
            print(f"tool: exit {name}")

    def after_agent(self, state, runtime):
        print("after_agent")