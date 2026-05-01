#!/usr/bin/env python3
"""Unit tests for hs_gen_grade.py — focus on the answer-extraction and
task-loading logic, since those are the parts that can silently break a
benchmark run without crashing."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import hs_gen_grade as hgg


class ParseAnswerTests(unittest.TestCase):
    def test_explicit_answer_line(self):
        self.assertEqual(hgg.parse_answer("Some reasoning.\nAnswer: B"), "B")

    def test_answer_with_parens(self):
        self.assertEqual(hgg.parse_answer("Answer: (C)"), "C")

    def test_lowercase_answer(self):
        self.assertEqual(hgg.parse_answer("answer: d"), "D")

    def test_final_answer_phrase(self):
        self.assertEqual(hgg.parse_answer("My final answer is A."), "A")

    def test_picks_last_when_thinking_then_answer(self):
        reply = (
            "Let me think... A could work but B is wrong. "
            "Considering C and D... I'll go with D.\n"
            "Answer: D"
        )
        self.assertEqual(hgg.parse_answer(reply), "D")

    def test_thinking_with_alternates_picks_final(self):
        # Model rules things out before committing — must not latch onto
        # the first letter mentioned.
        reply = "Option A is wrong. Option B is wrong. Answer: C"
        self.assertEqual(hgg.parse_answer(reply), "C")

    def test_fallback_last_letter_in_tail(self):
        reply = "I think the answer is B."
        self.assertEqual(hgg.parse_answer(reply), "B")

    def test_returns_none_on_no_letter(self):
        self.assertIsNone(hgg.parse_answer("I cannot determine the answer."))

    def test_returns_none_on_empty(self):
        self.assertIsNone(hgg.parse_answer(""))


class LoadTasksTests(unittest.TestCase):
    def test_parses_six_line_blocks(self):
        content = (
            "Some context here\n"
            "2\n"
            "ending zero\n"
            "ending one\n"
            "ending two\n"
            "ending three\n"
            "Another context\n"
            "0\n"
            "a\n"
            "b\n"
            "c\n"
            "d\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write(content)
            path = Path(f.name)
        try:
            tasks = hgg.load_tasks(path)
        finally:
            path.unlink()
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]["gold"], 2)
        self.assertEqual(tasks[0]["endings"][2], "ending two")
        self.assertEqual(tasks[1]["gold"], 0)


class BuildPromptTests(unittest.TestCase):
    def test_includes_all_four_choices_with_letters(self):
        task = {
            "ctx": "A man walks into a bar. he",
            "gold": 1,
            "endings": ["flies away", "orders a drink", "becomes a fish", "explodes"],
        }
        prompt = hgg.build_prompt(task)
        for letter, ending in zip(hgg.LETTERS, task["endings"]):
            self.assertIn(f"{letter}. {ending}", prompt)
        self.assertIn("Answer:", prompt)


if __name__ == "__main__":
    unittest.main()
