"""Fictional regressions from the retained first real dialogue review."""
import io
import json
import unittest
from unittest.mock import patch

from app.answer_checks import answer_issues
from app.followup import prepare
from app.intake_review import propose
from app.model import ModelError, complete
from app.service import ChatService
from tests.test_answer_checks import answer, envelope
from tests.test_dialogue_policy import CONFIG, fictional_answer, plan


class RealDialogueRegressionTests(unittest.TestCase):
    def test_combined_and_legacy_prompts_include_complete_patch_contract(self):
        for context in (None, {'coverage': 'available', 'candidate_questions': [], 'reference_passages': []}):
            raw = io.BytesIO(json.dumps({'choices': [{'message': {'content': json.dumps(plan())}}]}).encode())
            with patch('app.intake_review.urlopen', return_value=raw) as network:
                propose(CONFIG, prepare('My skin itches.'), context)
            system = json.loads(network.call_args.args[0].data)['messages'][0]['content']
            self.assertIn('"text":"exact user quote"', system)
            self.assertIn('"status":"reported"', system)
            self.assertIn('NEVER value', system)

    def test_duration_correction_order_in_three_languages_without_model(self):
        for question in ['更正，是三天，不是两天', '更正，是三天，不是兩天',
                         '不是两天，是三天', 'Actually three days, not two days.',
                         'Not two days but three days.', 'Not two days, three days.']:
            ep = prepare(question, ['My throat hurts for two days.'], [[]])
            self.assertIn(ep.facts['duration']['text'], ['三天', 'three days'])
            self.assertEqual(ep.facts['duration']['status'], 'reported')

    def test_rejected_duration_without_replacement_is_unresolved(self):
        for question in ['不是两天', 'Not two days.']:
            ep = prepare(question, ['My throat hurts for two days.'], [[]])
            self.assertEqual(ep.facts['duration']['status'], 'unresolved')
            self.assertEqual(ep.facts['duration']['text'], question)

    def test_malformed_patch_cannot_revert_corrected_duration(self):
        malformed = plan(patches=[{'field': 'duration', 'text': '是三天，不是兩天', 'turn': 1}])
        with patch('app.intake_review.propose', return_value=malformed), patch('app.service.complete', side_effect=fictional_answer):
            r = ChatService(CONFIG).ask('更正，是三天，不是兩天', context=['我喉嚨痛兩天'], context_questions=[[]])
        f = {v['id']: v for v in r['follow_up']['reported']}
        self.assertEqual(f['duration']['text'], '三天')
        self.assertEqual(r['follow_up']['intake_review']['status'], 'fallback')
        self.assertIsNotNone(r['notice'])

    def test_common_site_onset_and_side_survive_model_outage(self):
        prior = ['My skin itches.', 'My left elbow, since lunchtime, just a little itchy.']
        with patch('app.intake_review.propose', side_effect=ModelError('offline')), patch('app.service.complete', side_effect=fictional_answer):
            r = ChatService(CONFIG).ask('Actually the right elbow, not the left.', context=prior, context_questions=[['location'], []])
        facts = {v['id']: v['text'] for v in r['follow_up']['reported']}
        self.assertEqual(facts['location'], 'elbow')
        self.assertEqual(facts['duration'], 'since lunchtime')
        self.assertEqual(facts['side'], 'right')
        self.assertEqual(r['follow_up']['questions'], [])
        for q in ['右侧，不是左侧', '右側，不是左側']:
            self.assertIn(prepare(q, ['我左脚痛'], [[]]).facts['side']['text'], ['右侧', '右側'])

    def test_ulcer_alternative_is_not_a_lump_duration(self):
        passages = [{'id': 'nhs-throat-en:seek-care'}]
        for text in ['伴有口腔或颈部肿块、或口腔溃疡持续超过三周，建议就医。',
                     '伴有口腔或頸部腫塊、持續超過三週的口腔潰瘍，建議就醫。',
                     '伴有口腔或頸部腫塊、或口腔潰瘍持續超過三週，建議就醫。',
                     'Seek care for a mouth or neck lump or a mouth ulcer lasting more than three weeks.']:
            self.assertNotIn('throat_duration_scope', answer_issues('My throat hurts.', answer(text), passages))
        for text in ['颈部肿块持续超过三周，或有口腔溃疡，应就医。',
                     '口腔肿块、溃疡持续超过三周应就医。',
                     'Seek care for a neck lump lasting three weeks or a mouth ulcer.']:
            self.assertIn('throat_duration_scope', answer_issues('My throat hurts.', answer(text), passages))

    def test_throat_restrictions_are_scoped_and_not_replaced_by_vague_cautions(self):
        passages = [{'id': 'nhs-throat-en:self-care'}]
        for text in ['用温盐水漱口，吐掉。', '用溫鹽水漱口，吐出。',
                     'Gargle with warm salt water and spit it out.',
                     '用温盐水漱口，儿童不应尝试。', 'Gargle with salty water; children should not try this.',
                     '用温水漱口后吐出，儿童不应尝试。',
                     'Gargle with warm water, then spit; children should not try this.',
                     'Gargle with half a teaspoon of salt in warm water, then spit; children should not try this.',
                     '含硬糖，注意幼儿防噎。', 'Suck hard sweets; watch for choking.']:
            self.assertIn('throat_procedure_conditions', answer_issues('Self-care?', answer(text), passages))
            self.assertNotIn('throat_procedure_conditions', answer_issues('Self-care?', answer(text), []))
        for text in ['用温盐水漱口后吐掉，不要吞下；儿童不应尝试此法。',
                     '用溫鹽水漱口後吐出；兒童不應嘗試此法。',
                     'Gargle with warm salt water and spit it out; children should not try this.',
                     '用溫鹽水漱口後吐出不吞嚥；此方法不適用於兒童。',
                     '含食冰塊或硬糖，但切勿讓幼童含食小型堅硬物品以防噎住。',
                     'Children should not gargle. Drink water.', '儿童不应漱口，多喝水。',
                     '含硬糖（注意幼儿有窒息风险，勿给小硬物）。',
                     '可含硬糖，但不要给幼儿小而硬的物品吸吮，以免窒息。',
                     '可含硬糖，但不要給幼兒小而硬的物品吸吮，以免窒息。',
                     'Suck hard sweets, but do not give young children anything small and hard to suck because of choking risk.',
                     'Drink water, eat cool or soft foods and avoid smoke.']:
            self.assertNotIn('throat_procedure_conditions', answer_issues('Self-care?', answer(text), passages))

    def test_silence_does_not_exclude_care_criteria(self):
        q = 'Latest user-reported details: sore throat for two days. Other findings unknown.'
        for text in ['您未提及上述症状，这些标准并未被触发，但不保证安全等待。',
                     '您未提及上述症狀，這些標準並未被觸發，但不保證安全等待。',
                     'These criteria are not triggered because you did not mention these signs.']:
            self.assertIn('individual_exclusion', answer_issues(q, answer(text), []))
        self.assertNotIn('individual_exclusion', answer_issues(q, answer('Unmentioned signs remain unknown. These are conditional criteria.'), []))

    def test_short_duration_and_silence_cannot_justify_waiting(self):
        q = 'Latest user-reported details: two days. Unknown other signs.'
        passages = [{'id': 'nhs-throat-en:seek-care'}]
        for text in ['由于目前症状仅持续两天且未提及警示症状，建议继续观察，若持续再考虑就诊。',
                     '目前未提及这些症状，建议您继续观察。', '目前未提及這些症狀，建議您繼續觀察。',
                     '在等待期間，可以多飲水。',
                     '由於目前症狀僅持續兩天且未提及警示症狀，建議繼續觀察，若持續再考慮就診。',
                     'Since it has only been two days, you can monitor your symptoms before seeking care.']:
            self.assertIn('individual_exclusion', answer_issues(q, answer(text), passages))
        for text in ['未提及的症状仍是未知；不能根据两天病程判断是否需要就医。',
                     '不建议您继续观察。', '建议您不要等待。',
                     'You cannot wait.',
                     'You should not wait and see.', 'Do not wait or assume unmentioned symptoms are absent.']:
            self.assertNotIn('individual_exclusion', answer_issues(q, answer(text), passages))

    def test_unchanged_baseline_is_not_a_normal_finding(self):
        for baseline, normal in [('呼吸和平时一样', '呼吸正常'), ('呼吸和平時一樣', '呼吸正常'),
                                 ('breathing as usual', 'normal breathing')]:
            q = 'Latest user-reported details: ' + baseline
            self.assertIn('reported_baseline', answer_issues(q, answer(normal), []))
            self.assertNotIn('reported_baseline', answer_issues(q, answer(baseline), []))
        q = 'Latest user-reported details: 呼吸和平时一样'
        self.assertNotIn('reported_baseline', answer_issues(q, answer('这不代表呼吸正常。'), []))
        self.assertNotIn('reported_baseline', answer_issues('Latest user-reported details: breathing is normal', answer('normal breathing'), []))

    def test_restriction_failure_uses_only_one_repair_then_fallback(self):
        passages = [{'id': 'nhs-throat-en:self-care', 'title': 'Fictional', 'language': 'en', 'jurisdiction': 'England',
                     'locator': 'fixture', 'updated': '2026-11-16', 'text': 'Fictional source fixture.'}]
        bad = answer('Gargle with salty water.', passages[0]['id'])
        with patch('app.model.urlopen', side_effect=lambda *a, **kw: envelope(bad)) as network:
            with self.assertRaises(ModelError):
                complete(CONFIG, 'General throat care?', 'en', passages)
        self.assertEqual(network.call_count, 2)
