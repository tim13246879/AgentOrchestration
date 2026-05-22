import pytest

from src.sdk.agent import BaseAgent


class ExampleAgent(BaseAgent):
    async def setup(self) -> None:
        pass

    async def handle_task(self, task):
        return task

    async def cleanup(self) -> None:
        pass


class TestBaseAgentMetadata:
    def setup_method(self):
        self.agent = ExampleAgent("agent-1", "example")

    def test_set_metadata_accepts_non_empty_string_keys(self):
        self.agent.set_metadata("trace_id", "abc-123")

        assert self.agent.get_metadata("trace_id") == "abc-123"

    @pytest.mark.parametrize("key", ["", "   ", "\t\n"])
    def test_set_metadata_rejects_blank_keys(self, key):
        with pytest.raises(ValueError, match="non-empty string"):
            self.agent.set_metadata(key, "value")

        assert self.agent.get_metadata(key) is None

    @pytest.mark.parametrize("key", [None, 123, ("trace_id",)])
    def test_set_metadata_rejects_non_string_keys(self, key):
        with pytest.raises(TypeError, match="must be a string"):
            self.agent.set_metadata(key, "value")
