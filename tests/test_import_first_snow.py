from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import import_first_snow as importer


class ImportTests(unittest.TestCase):
    def render(self, source):
        sections, expected = importer.parse_chapter(source)
        rendered = [importer.render_section(section) for section in sections]
        importer.verify_rendered(rendered, expected)
        return sections, rendered, expected

    def test_prose_messages_and_unread_counts_keep_order(self):
        _, rendered, expected = self.render(
            'Before.\n\n→[Friend]\n\n{A message. 1}\n\n'
            'Narration.\n\n←{A reply.}\n\nAfter.'
        )
        self.assertEqual(expected, ['Before.', 'A message. 1', 'Narration.', 'A reply.', 'After.'])
        self.assertIn('class="unread"', rendered[0])
        self.assertIn('data-sender="Friend"', rendered[0])
        self.assertLess(rendered[0].index('Narration.'), rendered[0].index('A reply.'))

    def test_ordinary_numbers_are_not_unread_counts(self):
        sections, _, expected = self.render('→[Friend]\n\n→{Meet at 1}')
        self.assertEqual(sections[0][0].unread, '')
        self.assertEqual(expected, ['Meet at 1'])

    def test_notification_stack_has_no_chat_bubbles(self):
        _, rendered, _ = self.render('↓[Friend]\n\n↓{One.}\n\n↓[Friend]\n\n↓{Two.}\n\nNarration.')
        self.assertEqual(rendered[0].count('class="notification-stack"'), 1)
        self.assertEqual(rendered[0].count('class="notification-card"'), 2)
        self.assertNotIn('class="message-bubble"', rendered[0])

    def test_markup_sections_and_memo_preserve_text(self):
        sections, rendered, expected = self.render(
            '<gray-text>Remembered <em>words</em>.</gray-text>\n\n✻ ✻ ✻\n\n<memo>A note & a brace {.</memo>'
        )
        self.assertEqual(len(sections), 2)
        self.assertEqual(expected, ['Remembered words.', 'A note & a brace {.'])
        self.assertIn('class="gray-text"', rendered[0])
        self.assertIn('class="sticky-note"', rendered[1])

    def test_draft_is_not_sent_and_keeps_prose_order(self):
        sections, rendered, expected = self.render('Before.\n\n[...]{A draft.}\n\nSent afterward.')
        self.assertEqual(sections[0][1].kind, 'draft')
        self.assertEqual(expected, ['Before.', 'A draft.', 'Sent afterward.'])
        self.assertIn('aria-label="Unsent draft message"', rendered[0])
        self.assertNotIn('class="message-bubble"', rendered[0])

    def test_invalid_markup_and_messages_stop(self):
        for source in ['→{Missing sender}', '→[Friend]\n\nNarration.', '<gray-text>Unclosed', '<script>bad</script>', '[...]{Broken']:
            with self.subTest(source=source), self.assertRaises(importer.ImportError):
                importer.parse_chapter(source)

    def test_generated_text_corruption_is_detected(self):
        _, rendered, expected = self.render('The original sentence.')
        with self.assertRaises(importer.ImportError):
            importer.verify_rendered([rendered[0].replace('original', 'changed')], expected)


if __name__ == '__main__':
    unittest.main()
