import asyncio

from src.agent.executor import AgentExecutor


async def echo_handler(agent_id, task):
    return {"agent_id": agent_id, "task": task}


class TestAgentExecutor:
    def test_result_storage_keeps_only_most_recent_results(self):
        executor = AgentExecutor(max_results=2)

        first_id = asyncio.run(
            executor.execute("agent-1", {"id": "task-1"}, echo_handler)
        )
        second_id = asyncio.run(
            executor.execute("agent-1", {"id": "task-2"}, echo_handler)
        )
        third_id = asyncio.run(
            executor.execute("agent-1", {"id": "task-3"}, echo_handler)
        )

        assert executor.get_result(first_id) is None
        assert executor.get_result(second_id)["task_id"] == "task-2"
        assert executor.get_result(third_id)["task_id"] == "task-3"
        assert len(executor._results) == 2
        assert len(executor._result_stored_at) == 2

    def test_result_ttl_expires_stored_results(self):
        executor = AgentExecutor(max_results=10, result_ttl_seconds=5)

        execution_id = asyncio.run(
            executor.execute("agent-1", {"id": "short-lived"}, echo_handler)
        )
        assert executor.get_result(execution_id)["task_id"] == "short-lived"

        executor._result_stored_at[execution_id] -= 10

        assert executor.get_result(execution_id) is None
        assert execution_id not in executor._result_stored_at

    def test_zero_max_results_disables_result_storage(self):
        executor = AgentExecutor(max_results=0)

        execution_id = asyncio.run(
            executor.execute("agent-1", {"id": "drop"}, echo_handler)
        )

        assert executor.get_result(execution_id) is None
        assert executor._results == {}
