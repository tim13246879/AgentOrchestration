import asyncio
import json

import pytest

from src.agent.executor import AgentExecutor


def run(coro):
    return asyncio.run(coro)


class TestAgentExecutorResults:
    def test_execute_stores_json_serializable_terminal_result(self):
        async def handler(agent_id, task):
            return {"ok": True, "items": [task["id"], agent_id]}

        executor = AgentExecutor()
        execution_id = run(
            executor.execute("agent-1", {"id": "task-1"}, handler)
        )

        result = executor.get_result(execution_id)
        assert result["status"] == "completed"
        assert result["result"] == {"ok": True, "items": ["task-1", "agent-1"]}
        json.dumps(result, allow_nan=False)

    @pytest.mark.parametrize(
        "value",
        [object(), {"tags": {"alpha", "beta"}}, float("nan")],
    )
    def test_execute_records_failed_terminal_result_for_non_json_values(
        self,
        value,
    ):
        async def handler(agent_id, task):
            return {"value": value}

        executor = AgentExecutor()
        execution_id = run(
            executor.execute("agent-1", {"id": "task-1"}, handler)
        )

        result = executor.get_result(execution_id)
        assert result["status"] == "failed"
        assert result["execution_id"] == execution_id
        assert result["agent_id"] == "agent-1"
        assert result["task_id"] == "task-1"
        assert "JSON serializable" in result["error"]
        assert "result" not in result
        assert executor._active_tasks == {}
        json.dumps(result, allow_nan=False)

    def test_concurrent_serialization_failures_record_one_outcome_each(self):
        async def handler(agent_id, task):
            await asyncio.sleep(0)
            return {"bad": object()}

        async def run_many():
            executor = AgentExecutor(max_concurrent=2)
            execution_ids = await asyncio.gather(
                executor.execute("agent-1", {"id": "task-1"}, handler),
                executor.execute("agent-1", {"id": "task-2"}, handler),
            )
            return executor, execution_ids

        executor, execution_ids = run(run_many())

        assert len(execution_ids) == 2
        assert set(execution_ids) == set(executor._results)
        assert executor._active_tasks == {}
        for execution_id in execution_ids:
            result = executor.get_result(execution_id)
            assert result["status"] == "failed"
            assert "JSON serializable" in result["error"]

    def test_failed_result_keeps_terminal_outcome_with_unsafe_task_id(self):
        async def handler(agent_id, task):
            return {"bad": object()}

        task_id = object()
        executor = AgentExecutor()
        execution_id = run(
            executor.execute("agent-1", {"id": task_id}, handler)
        )

        result = executor.get_result(execution_id)
        assert result["status"] == "failed"
        assert result["task_id"] == str(task_id)
        json.dumps(result, allow_nan=False)
