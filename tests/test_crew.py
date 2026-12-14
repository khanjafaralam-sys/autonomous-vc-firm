"""Runs all seven agents with a scripted model, so the wiring is tested without Ollama."""
import pytest

pytest.importorskip("crewai")
from crewai import BaseLLM  # noqa: E402

from vc_firm import crew  # noqa: E402


class Scripted(BaseLLM):
    def __init__(self):
        super().__init__(model="scripted")

    def call(self, messages, *args, **kwargs):
        text = messages if isinstance(messages, str) else str(messages[-1]["content"])
        answer = "Memo: they ask for $2M and have 777 users." if "4-paragraph" in text else "NO: Hard Pass." if "YES or NO" in text else "Noted."
        return f"Thought: I now can give a great answer\nFinal Answer: {answer}"

    def supports_function_calling(self):
        return False


def test_seven_agents_run_and_invented_numbers_are_flagged(monkeypatch):
    monkeypatch.setattr(crew, "local_llm", Scripted())
    report, verdict = crew.run_due_diligence("AeroDrive is raising $2M to build flying cars.")
    assert "Memo:" in report and "777" in report.split("Number check")[1]
    assert verdict.startswith("NO")
