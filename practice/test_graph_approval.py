"""验证主图的审批指令和写入边界，不调用在线模型。"""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from anthropic.types import TextBlock, ToolUseBlock
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

import graph_agent


def initial_state(task):
    return {
        "messages": [{"role": "user", "content": task}],
        "stop_reason": None,
        "request_count": 0,
        "tool_call_count": 0,
        "answer": "",
        "pending_tool_results": [],
        "pending_changes": [],
        "approved": False,
    }


def response(*blocks, stop_reason="end_turn"):
    return SimpleNamespace(content=list(blocks), stop_reason=stop_reason)


class GraphApprovalTests(unittest.TestCase):
    def test_model_receives_application_approval_instructions(self):
        messages = Mock()
        messages.create.return_value = response(TextBlock(type="text", text="你好"))
        graph = graph_agent.build_graph(SimpleNamespace(messages=messages), "test-model", InMemorySaver())

        graph.invoke(initial_state("你好"), {"configurable": {"thread_id": "instruction-test"}})

        system = messages.create.call_args.kwargs.get("system")
        self.assertIsInstance(system, str, "主 Agent 必须向模型说明应用负责审批")
        for term in ("replace_text", "preview_replace", "waiting_approval", "审批"):
            self.assertIn(term, system)

    def test_replace_waits_and_obeys_both_approval_decisions(self):
        for approved in (True, False):
            with self.subTest(approved=approved), TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "practice").mkdir()
                target = root / "sample.py"
                target.write_text('message = "hello"\n', encoding="utf-8")
                messages = Mock()
                messages.create.side_effect = [
                    response(ToolUseBlock(
                        type="tool_use", id="toolu_replace", name="replace_text",
                        input={"path": "sample.py", "old_text": "hello", "new_text": "你好"},
                    ), stop_reason="tool_use"),
                    response(TextBlock(type="text", text="已处理审批结果")),
                ]
                graph = graph_agent.build_graph(SimpleNamespace(messages=messages), "test-model", InMemorySaver())
                config = {"configurable": {"thread_id": f"approval-{approved}"}}

                with patch.object(graph_agent, "__file__", str(root / "practice" / "graph_agent.py")):
                    paused = graph.invoke(initial_state("修改文件，并先展示差异等待审批"), config)
                    self.assertIn("__interrupt__", paused)
                    self.assertEqual(graph.get_state(config).next, ("review_changes",))
                    self.assertEqual(target.read_text(encoding="utf-8"), 'message = "hello"\n')

                    finished = graph.invoke(Command(resume=approved), config)

                expected = 'message = "你好"\n' if approved else 'message = "hello"\n'
                self.assertEqual(target.read_text(encoding="utf-8"), expected)
                self.assertEqual(finished["request_count"], 2)
                self.assertEqual(finished["tool_call_count"], 1)
                tool_result = finished["messages"][-2]["content"][0]
                self.assertEqual(json.loads(tool_result["content"])["ok"], approved)
                self.assertEqual(tool_result["is_error"], not approved)
                for call in messages.create.call_args_list:
                    self.assertIsInstance(call.kwargs.get("system"), str)

    def test_preview_only_keeps_file_unchanged_without_creating_approval(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "practice").mkdir()
            target = root / "sample.py"
            target.write_text('message = "hello"\n', encoding="utf-8")
            messages = Mock()
            messages.create.side_effect = [
                response(ToolUseBlock(
                    type="tool_use", id="toolu_preview", name="preview_replace",
                    input={"path": "sample.py", "old_text": "hello", "new_text": "你好"},
                ), stop_reason="tool_use"),
                response(TextBlock(type="text", text="仅展示差异，未申请写入")),
            ]
            graph = graph_agent.build_graph(SimpleNamespace(messages=messages), "test-model", InMemorySaver())
            config = {"configurable": {"thread_id": "preview-only"}}
            with patch.object(graph_agent, "__file__", str(root / "practice" / "graph_agent.py")):
                finished = graph.invoke(initial_state("只预览差异，不执行修改"), config)

            self.assertNotIn("__interrupt__", finished)
            self.assertEqual(finished["pending_changes"], [])
            self.assertEqual(target.read_text(encoding="utf-8"), 'message = "hello"\n')


if __name__ == "__main__":
    unittest.main()
