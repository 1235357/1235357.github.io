"""Check the handoff from the guide's fictional table to Chapter 04."""
from pathlib import Path
import unittest

import markdown

from rag_reading import render_guide


class GuideTransferTest(unittest.TestCase):
    def test_readers_can_inspect_each_question_before_the_answer(self):
        for public in (False, True):
            with self.subTest(public_release=public):
                guide = render_guide(public_release=public)
                exercise = guide.split('id="source-exercise-title"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(exercise.count('<details>'), 2)
                first, second, _ = exercise.split('</details>')
                prompt, answer = first.split('<details>')
                self.assertIn('Fictional teaching example', prompt)
                self.assertNotIn('from Chapter 04', prompt)
                self.assertIn('Net income', prompt)
                self.assertIn('Dollars in millions', prompt)
                self.assertNotIn('240 million dollars', prompt)
                self.assertIn('240 million dollars', answer)
                prompt, answer = second.split('<details>')
                self.assertIn('different table', prompt)
                self.assertIn('Revenue | 240 | 180', prompt)
                self.assertIn('missing', prompt)
                self.assertIn('href="../04-preserve-evidence-before-embedding.html#your-learning-task"', prompt)
                self.assertNotIn('$240,000', prompt)
                self.assertIn('USD thousands', answer)
                self.assertIn('$240,000', answer)
                self.assertNotIn('Follow this example through chunking', guide)
                self.assertNotIn('keep the 240 value', guide)

    def test_link_targets_the_unsolved_revenue_exercise(self):
        source = Path(__file__).parent / 'articles' / '04-preserve-evidence-before-embedding.md'
        body = source.read_text(encoding='utf-8').split('---\n', 2)[-1]
        chapter = markdown.markdown(body, extensions=['fenced_code', 'tables', 'toc'],
                                    extension_configs={'toc': {'toc_depth': '2-3'}})
        question = chapter.split('id="your-learning-task"', 1)[1].split('<details>', 1)[0]
        self.assertIn('Revenue | 240 | 180', question)
        self.assertIn('FY2025 | FY2024', question)
        self.assertNotIn('$240,000', question)
