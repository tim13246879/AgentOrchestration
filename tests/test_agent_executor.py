import asyncio

import pytest

from src.agent.executor import AgentExecutor


class TestAgentExecutor:
    def test_default_max_concurrent_is_valid(self):
        executor = AgentExecutor()

        assert executor.max_concurrent == 5

    @pytest.mark.parametrize("max_concurrent", [0, -1])
    def test_rejects_non_positive_max_concurrent(self, max_concurrent):
        with pytest.raises(ValueError, match="positive integer"):
            AgentExecutor(max_concurrent=max_concurrent)

    @pytest.mark.parametrize("max_concurrent", [1.5, "2", True])
    def test_rejects_non_integer_max_concurrent(self, max_concurrent):
        with pytest.raises(TypeError, match="positive integer"):
            AgentExecutor(max_concurrent=max_concurrent)

    def test_execute_uses_valid_concurrency_setting(self):
        executor = AgentExecutor(max_concurrent=1)

        async def handler(agent_id, task):
            return {"agent_id": agent_id, "task": task["id"]}

        execution_id = asyncio.run(executor.execute("agent-1", {"id": "task-1"}, handler))

        assert executor.get_result(execution_id)["result"] == {
            "agent_id": "agent-1",
            "task": "task-1",
        }
