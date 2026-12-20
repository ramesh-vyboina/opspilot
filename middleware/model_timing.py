from langchain.agents.middleware import (
    wrap_model_call,
    ModelRequest,
    ModelResponse)
from collections.abc import Callable
import time

@wrap_model_call
def log_model_latency(
    request: ModelRequest, 
    handler: callable[[ModelRequest],ModelResponse]):
    start = time.perf_counter()
    try:
        return handler(request)
    finally:
        print(f"{time.perf_counter() - start:.2f} s")