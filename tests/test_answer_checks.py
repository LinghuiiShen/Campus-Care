"""Regressions based on observed fictional model errors and repair behavior."""
import io
import json
import unittest
from unittest.mock import patch

from app.answer_checks import answer_issues
from app.model import ModelError, Settings, complete
from app.retrieval import Retriever
from app.service import ChatService


QUESTION = 'How should I wash my hands when they are visibly dirty?'
GOOD = ('Wash with liquid soap and water rather than handrub alone: wet hands, lather, '
        'rub away from running water for at least 20 seconds without rinsing during rubbing, '
        'rinse thoroughly, dry thoroughly with a clean towel or paper towel, and avoid touching the tap directly again.')
BAD = 'Use soap and water. When hands are not visibly dirty, alcohol handrub is an alternative.'


def answer(text, source='chp-hand-en:method'):
    return {'insufficient_evidence': False, 'claims': [{'text': text, 'source_ids': [source]}]}


def envelope(value):
    return io.BytesIO(json.dumps({'choices': [{'message': {'content': json.dumps(value)}}]}).encode())


class AnswerCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.passages = [p for p in Retriever().all_chunks if p['id'] == 'chp-hand-en:method']
        cls.settings = Settings(True, 'http://127.0.0.1:11436/v1/chat/completions', 'fictional-test', json_mode=True)

    def test_observed_personal_exclusion_is_rejected_but_source_conditions_are_allowed(self):
        question = 'Latest user-reported details: breathing normal; chest pain unmentioned'
        bad = 'Since your breathing is normal, you do not currently meet the specific care-seeking criteria for shortness of breath or chest pain.'
        for draft in [bad, 'Since your cough started yesterday, it does not yet meet the duration threshold for a persistent cough.']:
            self.assertIn('individual_exclusion', answer_issues(question, answer(draft), []))
        for text in ['Seek advice if you feel short of breath or have chest pain.',
                     'I cannot determine whether you need a visit from this description alone.']:
            self.assertEqual(answer_issues(question, answer(text), []), [])

    def test_throat_ulcer_duration_cannot_be_moved_to_a_lump(self):
        passages = [{'id': 'nhs-throat-en:seek-care'}]
        for text in ['若伴有持續超過三週的口腔或頸部腫塊，應就醫。', 'See a GP for a neck lump lasting for three weeks.']:
            self.assertIn('throat_duration_scope', answer_issues('My throat hurts.', answer(text), passages))
        for text in ['若喉嚨痛伴隨口腔或頸部腫塊，或口腔潰瘍持續超過三週，應就醫。',
                     'Seek care for a mouth or neck lump, or a mouth ulcer lasting more than three weeks.']:
            self.assertEqual(answer_issues('My throat hurts.', answer(text), passages), [])

    def test_observed_clean_hands_alternative_keeps_all_exceptions(self):
        for text in [BAD,
                     '雙手若沒有明顯污垢，可使用70-80%酒精搓手液。',
                     '双手若没有明显污垢，可以使用70-80%酒精搓手液。']:
            self.assertIn('handrub_exceptions', answer_issues('Can I use handrub?', answer(text), self.passages))
        qualified = ('When hands are not visibly dirty, handrub is an alternative except for blood or body fluids, '
                     'after toilet use or diaper changing; use soap and water in those situations.')
        self.assertEqual(answer_issues('Can I use handrub?', answer(qualified), self.passages), [])

    def test_missing_procedure_is_detected_but_unrelated_sources_are_not_checked(self):
        self.assertIn('washing_sequence', answer_issues(QUESTION, answer(BAD), self.passages))
        self.assertEqual(answer_issues(QUESTION, answer(GOOD), self.passages), [])
        self.assertEqual(answer_issues(QUESTION, answer(BAD), [{'id': 'nhs-back-en:activity'}]), [])

    def test_observed_reversed_mask_ties_and_lossy_colour_rule(self):
        draft = answer('佩戴时系带式口罩需先固定后颈再固定头顶，有色面朝下。', 'chp-mask-en:handling')
        issues = answer_issues('How do I put on a surgical mask?', draft, [{'id': 'chp-mask-en:handling'}])
        self.assertIn('mask_tie_order', issues)
        self.assertIn('mask_orientation', issues)
        corrected = answer('佩戴时遵循制造商说明，不要仅凭颜色或折叠方向判断。', 'chp-mask-en:handling')
        self.assertEqual(answer_issues('How do I put on a surgical mask?', corrected,
                                       [{'id': 'chp-mask-en:handling'}]), [])

    def test_removing_an_ear_loop_mask_includes_holding_the_loops(self):
        passages = [{'id': 'chp-mask-en:handling'}]
        missing = answer('除下口罩時，耳掛式應輕柔地從面部取下，避免觸摸外側。', 'chp-mask-en:handling')
        self.assertIn('mask_removal', answer_issues('How do I remove a mask?', missing, passages))
        fixed = answer('除下口罩時，握住兩側耳掛輕輕取下，避免觸摸外側。', 'chp-mask-en:handling')
        self.assertEqual(answer_issues('How do I remove a mask?', fixed, passages), [])

    def test_one_repair_retains_both_drafts_only_in_explicit_evaluation_audit(self):
        audit = []
        with patch('app.model.urlopen', side_effect=[envelope(answer(BAD)), envelope(answer(GOOD))]) as upstream:
            result = complete(self.settings, QUESTION, 'en', self.passages, audit=audit)
        self.assertEqual(result['claims'][0]['text'], GOOD)
        self.assertEqual(upstream.call_count, 2)
        self.assertEqual(len(audit), 2)
        self.assertTrue(audit[0]['issues'])
        self.assertEqual(audit[1]['issues'], [])
        repair = json.loads(upstream.call_args.args[0].data)['messages'][-1]['content']
        self.assertIn('Rewrite the COMPLETE answer', repair)

    def test_failed_repair_returns_explicit_source_fallback_without_bad_claims(self):
        with patch('app.model.urlopen', side_effect=[envelope(answer(BAD)), envelope(answer(BAD))]) as upstream:
            result = ChatService(self.settings).ask(QUESTION, 'en', 'en')
        self.assertEqual(upstream.call_count, 2)
        self.assertEqual(result['mode'], 'extractive')
        self.assertEqual(result['claims'], [])
        self.assertTrue(result['notice'])

    def test_invalid_citation_does_not_get_a_repair_that_relaxes_validation(self):
        with patch('app.model.urlopen', return_value=envelope(answer(GOOD, 'fabricated'))) as upstream:
            with self.assertRaises(ModelError):
                complete(self.settings, QUESTION, 'en', self.passages)
        self.assertEqual(upstream.call_count, 1)
