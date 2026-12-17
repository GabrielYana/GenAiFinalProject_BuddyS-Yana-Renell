import unittest
from unittest.mock import patch
import importlib.util

from tools.project_tools import (
    search_knowledge, estimate_gross_pay, create_job_checklist,
    find_employment_resources,
)
from agent.memory import Conversation


class ProjectToolTests(unittest.TestCase):
    def test_rag_retrieves_peso_source(self):
        result = search_knowledge("What does PESO do for jobseekers?")
        self.assertEqual(result["status"], "ok")
        self.assertTrue(any("PESO" in match["text"] for match in result["matches"]))
        self.assertTrue(any("dole.gov.ph" in match["url"] for match in result["matches"]))

    def test_rag_reports_no_match(self):
        result = search_knowledge("quantum entanglement astrophysics")
        self.assertEqual(result["status"], "no_match")

    def test_pay_estimator(self):
        result = estimate_gross_pay(100, 40, 2)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["estimated_weekly_gross_php"], 4000)
        self.assertEqual(result["estimated_total_gross_php"], 8000)

    def test_job_checklist(self):
        result = create_job_checklist("IT support", "entry_level", "interview")
        self.assertEqual(result["status"], "ok")
        self.assertGreaterEqual(len(result["checklist"]), 5)
        self.assertTrue(any("interview" in item.lower() or "questions" in item.lower() for item in result["checklist"]))

    def test_resource_finder(self):
        result = find_employment_resources("skills_training")
        self.assertEqual(result["status"], "found")
        self.assertTrue(any("TESDA" in item["name"] for item in result["resources"]))

    def test_session_memory_keeps_recent_messages(self):
        conversation = Conversation()
        for i in range(7):
            conversation.remember(f"user {i}", f"assistant {i}")
        self.assertEqual(len(conversation.messages), 10)
        self.assertEqual(conversation.messages[0]["content"], "user 2")

    @unittest.skipUnless(importlib.util.find_spec("langgraph") and importlib.util.find_spec("langchain_google_genai"), "Install project requirements to test the LangGraph workflow.")
    def test_graph_executes_tool_and_returns_observation(self):
        import agent.workflow as workflow
        calls = {"count": 0}
        def fake_choose(state):
            calls["count"] += 1
            if calls["count"] == 1:
                return {"tool": "estimate_gross_pay", "args": {
                    "hourly_rate_php": 100, "hours_per_week": 40, "weeks": 2
                }}
            self.assertEqual(state["observations"][0]["result"]["estimated_total_gross_php"], 8000)
            return {"answer": "The estimated gross total is PHP 8,000."}
        with patch.object(workflow, "choose", side_effect=fake_choose):
            result = workflow.reply("Estimate my gross pay.", [])
        self.assertIn("PHP 8,000", result["answer"])
        self.assertEqual(result["tools"], ["estimate_gross_pay"])


if __name__ == "__main__":
    unittest.main()
