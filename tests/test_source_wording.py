"""Fictional paraphrase regressions; these do not establish medical accuracy."""
import unittest
from unittest.mock import patch

from app.answer_checks import answer_issues
from app.model import Settings, complete, source_constraints
from app.retrieval import Retriever
from tests.test_answer_checks import answer, envelope


QUESTION = '咳嗽后双手有看得见的污垢，应该怎样洗手？'
SIMPLIFIED = (
    '先用流动水打湿双手；涂上液体肥皂并搓出泡沫；离开水流处搓揉双手至少20秒，'
    '搓揉过程中不要冲掉肥皂；然后用流动水彻底冲净；用干净的毛巾或纸巾彻底擦干；'
    '最后避免双手再次直接触碰水龙头，例如用纸巾包住水龙头再关闭。')
TRADITIONAL = (
    '先用流動水打濕雙手；塗上梘液並搓出泡沫；遠離水流處搓揉雙手至少二十秒，'
    '搓揉過程中不要沖掉梘液；然後用流動水徹底沖淨；用乾淨毛巾或紙巾徹底擦乾；'
    '最後避免雙手再次直接觸碰水龍頭。')


class SourceWordingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.passages = [p for p in Retriever().all_chunks if p['id'] == 'chp-hand-en:method']

    def test_equivalent_washing_phrases_are_not_missing_steps(self):
        for text in [SIMPLIFIED, TRADITIONAL,
                     SIMPLIFIED.replace('离开水流', '远离流水'),
                     TRADITIONAL.replace('遠離水流', '離開流水'),
                     SIMPLIFIED.replace('离开水流', '远离水流').replace('不要冲掉肥皂', '不要冲掉泡沫')]:
            with self.subTest(text=text):
                self.assertEqual(answer_issues(QUESTION, answer(text), self.passages), [])

    def test_omitting_a_required_step_still_fails(self):
        for omitted in ['先用流动水打湿双手；', '涂上液体肥皂并搓出泡沫；',
                        '离开水流处', '至少20秒', '搓揉过程中不要冲掉肥皂；',
                        '然后用流动水彻底冲净；', '用干净的毛巾或纸巾彻底擦干；',
                        '最后避免双手再次直接触碰水龙头，例如用纸巾包住水龙头再关闭。']:
            with self.subTest(omitted=omitted):
                self.assertIn('washing_sequence', answer_issues(
                    QUESTION, answer(SIMPLIFIED.replace(omitted, '')), self.passages))

    def test_rinsing_soap_during_rubbing_is_not_equivalent(self):
        for text in [SIMPLIFIED.replace('不要冲掉肥皂', '要冲掉肥皂'),
                     TRADITIONAL.replace('不要沖掉梘液', '要沖掉梘液')]:
            self.assertIn('washing_sequence', answer_issues(QUESTION, answer(text), self.passages))

    def test_a_prohibition_alone_cannot_satisfy_final_rinsing(self):
        text = ('Wet hands with liquid soap and lather. Rub away from running water for at least '
                '20 seconds; do not rinse off the soap during rubbing. Dry with a clean towel; '
                'avoid touching the tap directly again.')
        self.assertIn('washing_sequence', answer_issues('How do I wash hands?', answer(text), self.passages))
        text = text.replace('Dry with', 'Rinse thoroughly under running water, then dry with')
        self.assertEqual(answer_issues('How do I wash hands?', answer(text), self.passages), [])

    def test_valid_paraphrase_needs_no_repair_call(self):
        settings = Settings(True, 'http://127.0.0.1:11436/v1/chat/completions', 'fictional-test', json_mode=True)
        with patch('app.model.urlopen', side_effect=lambda *a, **kw: envelope(answer(SIMPLIFIED))) as upstream:
            result = complete(settings, QUESTION, 'zh-Hans', self.passages)
        self.assertEqual(result['claims'][0]['text'], SIMPLIFIED)
        self.assertEqual(upstream.call_count, 1)

    def test_quantities_and_independent_conditions_are_scoped_to_actual_sources(self):
        throat = source_constraints([{'id': 'nhs-throat-en:self-care'}])
        self.assertEqual(len(throat), 1)
        self.assertIn('a glass of warm water', throat[0]['instruction'])
        self.assertIn('spit', throat[0]['instruction'])
        avoid = source_constraints([{'id': 'nhs-headache-en:avoid'}])
        self.assertEqual(len(avoid), 1)
        self.assertIn('independent', avoid[0]['instruction'])
        care = source_constraints([{'id': 'nhs-headache-en:care'}])
        self.assertFalse(any('otherwise' in c['instruction'] for c in care))
        self.assertEqual(source_constraints([]), [])
