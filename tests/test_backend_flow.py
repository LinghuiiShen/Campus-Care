"""Fictional regressions for owner review; no real model or clinical validation."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app.model import Settings, ModelError
from app.service import ChatService
from app.team_protocol import deployment_revision
from tests.test_photos import IMAGE

CONFIG = Settings(True, 'http://localhost:9999/chat', 'fictional-model',
                  intake_review_enabled=True, vision_enabled=True)


class CarePriorityTests(unittest.TestCase):
    def care(self, question, expected, source, context=None, history=None):
        for image in (None, IMAGE):
            with self.subTest(question=question, image=bool(image)), \
                 patch('app.intake_review.propose') as intake, \
                 patch('app.service.observe') as vision, \
                 patch('app.service.complete') as generation:
                r = ChatService(CONFIG).ask(question, context=context,
                                           context_questions=history, image=image)
                self.assertEqual(r['route'], expected)
                self.assertIn(source, [s['id'] for s in r['sources']])
                self.assertEqual(r['generation_status'], 'not_attempted')
                self.assertEqual(r['follow_up']['questions'], [])
                self.assertEqual(r['follow_up']['question_history'][-1], [])
                self.assertTrue(r['follow_up']['questions_paused'])
                self.assertEqual(r['follow_up']['intake_review']['status'], 'skipped_priority_route')
                for call in (intake, vision, generation):
                    call.assert_not_called()

    def test_mixed_respiratory_warnings_in_both_orders_and_three_languages(self):
        for q in ['My throat hurts and I cannot swallow water. I also have itchy skin.',
                  'My skin is itchy. My throat hurts and I cannot swallow water.',
                  '我喉咙痛，不能吞咽，皮肤也痒', '我皮肤痒，喉咙也痛，不能吞咽',
                  '我喉嚨痛，不能吞嚥，皮膚也癢', '我皮膚癢，喉嚨也痛，不能吞嚥']:
            self.care(q, 'urgent', 'nhs-throat-en:emergency')

    def test_other_respiratory_warnings_not_hidden_by_skin_topic(self):
        self.care('My skin is itchy. My throat hurts and I have difficulty breathing.',
                  'urgent', 'nhs-throat-en:emergency')
        self.care('My skin is itchy. I have a cough and chest pain.',
                  'seek_care', 'nhs-cough-en:urgent')

    def test_sports_care_precedes_intake_and_photo(self):
        for q in ['My leg hurts after playing tennis and I cannot walk.',
                  '我腿痛，打了网球，现在不能承重', '我腿痛，打了網球，現在不能承重',
                  'My skin is itchy. My leg hurts after playing tennis and I cannot walk.']:
            self.care(q, 'seek_care', 'niams-sports-en:serious-signs')

    def test_cross_turn_sports_warning_before_optional_processing(self):
        first = ChatService(Settings()).ask('My leg hurts after playing tennis.')
        self.care('I cannot walk.', 'seek_care', 'niams-sports-en:serious-signs',
                  first['follow_up']['turns'], first['follow_up']['question_history'])

    def test_cross_turn_secondary_respiratory_warning(self):
        first = ChatService(Settings()).ask('My skin is itchy. My throat hurts.')
        self.care('I cannot swallow water.', 'urgent', 'nhs-throat-en:emergency',
                  first['follow_up']['turns'], first['follow_up']['question_history'])

    def test_negated_uncertain_hypothetical_quoted_or_other_person_not_positive(self):
        for q in ['My skin is itchy. My throat hurts but I can swallow water.',
                  'My skin is itchy. My throat hurts. I am not sure if I cannot swallow water.',
                  'My skin is itchy. If my throat hurts and I cannot swallow water, what happens?',
                  'My skin is itchy. My friend has a sore throat and cannot swallow water.',
                  'My skin is itchy. "My throat hurts and I cannot swallow water" is an example.',
                  '我皮肤痒，喉咙痛，但能吞咽', '我皮膚癢，喉嚨痛，但能吞嚥']:
            with self.subTest(question=q):
                r = ChatService(Settings()).ask(q)
                self.assertNotIn(r['route'], {'urgent', 'seek_care'})

    def test_later_swallow_correction_does_not_revive_warning(self):
        for first, reply in [
            ('My skin is itchy. My throat hurts and I cannot swallow water.', 'Actually I can swallow water now.'),
            ('我皮肤痒，喉咙痛，不能吞咽', '更正，现在能吞咽'),
            ('我皮膚癢，喉嚨痛，不能吞嚥', '更正，現在能吞嚥')]:
            service = ChatService(Settings())
            r = service.ask(first)
            self.assertEqual(r['route'], 'urgent')
            corrected = service.ask(reply, context=r['follow_up']['turns'],
                                    context_questions=r['follow_up']['question_history'])
            self.assertNotIn(corrected['route'], {'urgent', 'seek_care'})

    def test_uncertainty_correction_is_unknown_not_a_retained_positive(self):
        service = ChatService(Settings())
        first = service.ask('My skin is itchy. My throat hurts and I cannot swallow water.')
        r = service.ask('Actually I am not sure if I cannot swallow water.',
                        context=first['follow_up']['turns'],
                        context_questions=first['follow_up']['question_history'])
        self.assertNotIn(r['route'], {'urgent', 'seek_care'})

    def test_care_pause_does_not_bind_a_bare_reply_to_unshown_question(self):
        service = ChatService(Settings())
        first = service.ask('My skin is itchy. My throat hurts and I cannot swallow water.')
        r = service.ask('yes', context=first['follow_up']['turns'],
                        context_questions=first['follow_up']['question_history'])
        self.assertEqual(r['route'], 'urgent')
        self.assertFalse(any(f.get('response_to') for f in r['follow_up']['reported']
                             if f['turn'] == 1))


class AnswerProvenanceTests(unittest.TestCase):
    def test_status_is_configuration_only_and_makes_no_model_request(self):
        with patch('app.model.urlopen') as model, patch('app.intake_review.urlopen') as intake:
            status = ChatService(CONFIG).status()
            self.assertEqual(status['mode'], 'model')  # Existing contract stays intact.
            self.assertEqual(status['model_connection'], 'not_checked')
            self.assertEqual(ChatService(Settings()).status()['model_connection'], 'disabled')
            model.assert_not_called(); intake.assert_not_called()

    def test_enabled_model_can_return_rule_answer_without_generation(self):
        config = replace(CONFIG, intake_review_enabled=False)
        with patch('app.service.complete') as model:
            r = ChatService(config).ask('My throat hurts.')
            self.assertEqual((r['mode'], r['generation_status']), ('rule', 'not_attempted'))
            model.assert_not_called()

    def test_disabled_generated_failed_and_evidence_gap_are_distinct(self):
        question = 'How is a common cold different from flu?'
        offline = ChatService(Settings()).ask(question)
        self.assertEqual((offline['route'], offline['generation_status']), ('extractive', 'disabled'))
        self.assertNotIn('answer_model', offline)
        outcomes = [({'insufficient_evidence': False, 'claims': [
                         {'text': 'Fictional protocol fixture.', 'source_ids': ['nhs-cold-en:comparison']}]},
                     'generated', 'succeeded'),
                    ({'insufficient_evidence': True, 'claims': []}, 'insufficient_evidence', 'insufficient_evidence'),
                    (ModelError('private provider error'), 'extractive', 'failed')]
        for outcome, route, status in outcomes:
            kwargs = {'side_effect': outcome} if isinstance(outcome, Exception) else {'return_value': outcome}
            with patch('app.service.complete', **kwargs):
                r = ChatService(CONFIG).ask(question)
            self.assertEqual((r['route'], r['generation_status']), (route, status))
            self.assertEqual(r['answer_model'], 'fictional-model')
            self.assertNotIn('private provider error', str(r))
            if status == 'failed':
                self.assertTrue(r['sources']); self.assertFalse(r['claims'])
                self.assertNotIn('not connected', r['message'])

    def test_photo_generation_failure_is_reported_separately_from_observation(self):
        with patch('app.service.observe', return_value={
                'status': 'observed', 'observations': ['Fictional red area.'], 'features': ['redness']}), \
             patch('app.service.complete', side_effect=ModelError()), \
             patch('app.intake_review.propose', return_value={'patches': []}):
            r = ChatService(CONFIG).ask('My skin is itchy.', image=IMAGE)
        self.assertEqual(r['generation_status'], 'failed')
        self.assertEqual(r['photo']['status'], 'observed')
        self.assertFalse(r['claims'])


class RevisionTests(unittest.TestCase):
    def test_each_new_pipeline_stage_changes_revision_and_private_files_do_not(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path in ['app/service.py', 'app/intake_review.py', 'app/topic_support.py',
                         'app/vision.py', 'app/summary.py', 'knowledge/sources.json', 'knowledge/chunks.jsonl']:
                file = root / path; file.parent.mkdir(parents=True, exist_ok=True); file.write_text('original')
            with patch('app.team_protocol.ROOT', root):
                baseline = deployment_revision()
                for module in ('intake_review', 'topic_support', 'vision', 'summary'):
                    file = root / 'app' / (module + '.py')
                    file.write_text('changed')
                    self.assertNotEqual(baseline, deployment_revision(), module)
                    file.write_text('original')
                (root / '.env').write_text('fictional secret placeholder')
                (root / 'app/__pycache__').mkdir()
                (root / 'app/__pycache__/service.pyc').write_bytes(b'bytecode')
                self.assertEqual(baseline, deployment_revision())
                (root / 'app/new_stage.py').write_text('new module')
                self.assertNotEqual(baseline, deployment_revision())
