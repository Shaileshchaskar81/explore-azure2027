"""A fake model and a fake log service, so tests need no Azure and no money."""

import json
from collections.abc import Callable
from typing import Any

from agent_framework import BaseChatClient, ChatResponse, Content, FunctionInvocationLayer, Message


class FakeChatClient(FunctionInvocationLayer, BaseChatClient):
    """Plays a script: each step is a list of tool calls, or the final JSON answer."""

    def __init__(self, steps: list[Any]) -> None:
        super().__init__()
        self.steps = list(steps)
        self.seen: list[str] = []

    async def _inner_get_response(self, *, messages, stream, options, **kwargs):
        for message in messages:
            for content in message.contents:
                if content.type == "function_result":
                    self.seen.append(str(content.result))
        step = self.steps.pop(0)
        if isinstance(step, dict) and "answer" in step:
            return ChatResponse(
                messages=[
                    Message(
                        role="assistant",
                        contents=[Content.from_text(json.dumps(step["answer"]))],
                    )
                ]
            )
        contents = [
            Content.from_function_call(
                call_id=f"call{i}", name="query_logs", arguments=json.dumps(call)
            )
            for i, call in enumerate(step)
        ]
        return ChatResponse(messages=[Message(role="assistant", contents=contents)])


class FakeBackend:
    """Returns canned rows and remembers what it was asked."""

    def __init__(self, rows: Callable[[str], list[list]] | None = None) -> None:
        self.calls: list[str] = []
        self.rows = rows or (lambda query: [["shop-orders", 3002.0]])

    def run(self, workspace_id, query, start, end, timeout_seconds):
        self.calls.append(query)
        return ["AppRoleName", "avg_DurationMs"], self.rows(query)
