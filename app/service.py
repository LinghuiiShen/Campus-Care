"""Evidence QA and bounded current-complaint follow-up; no persisted patient data."""
import json
from pathlib import Path
import re
import time

from .model import ModelError, Settings, complete
from .retrieval import ROOT, Retriever, concepts
from .campus_support import decision as msk_decision, clarification, insufficient_message
from .followup import prepare as prepare_followup, respiratory_safety, ACTIVITY
from .topic_support import decision as topic_decision
from .vision import observe, validate_image, PHOTO_COPY
from .intake_review import review as review_intake, plan_questions, restore_facts
from .dialogue import context as dialogue_context, apply_plan, clear_questions
from .external_evidence import ExternalEvidence
from .web_search import WebSearch, topic_for

LANGUAGES = {'en': 'English', 'zh-Hans': '简体中文', 'zh-Hant': '繁體中文'}


def detect_language(question):
    if not re.search(r'[\u3400-\u9fff]', question):
        return 'en'
    return 'zh-Hant' if re.search(r'[請嗎麼雙潔體聲與會醫據這應該嚨傷風後]', question) else 'zh-Hans'


def boundary(question):
    text = question.lower()
    # Narrow prototype rules for explicit present-tense severe statements.
    # These do NOT establish that unmatched inputs are safe.
    for sentence in re.split(r'[.!?。！？;；,，\n]', text):
        negated = re.search(r"\b(?:not|never|no longer)\s+(?:gasping|choking)|(?:没有|沒有|并无|並無|不是).{0,8}(?:喘不过气|喘不過氣|无法呼吸|無法呼吸|呼吸非常困难|呼吸非常困難)", sentence)
        severe = (re.search(r"\b(?:i'm|i am|my friend is|someone is)\b.{0,70}\b(?:gasping|choking)\b", sentence)
                  or re.search(r"\b(?:i can(?:not|'t) breathe|i am unable to breathe)\b", sentence)
                  or re.search(r'(?:现在|現在|此刻|正在).{0,20}(?:喘不过气|喘不過氣|无法呼吸|無法呼吸|说不出话|說不出話|呼吸非常困难|呼吸非常困難)', sentence)
                  or re.search(r'(?:我|室友).{0,8}(?:喘不过气|喘不過氣|无法呼吸|無法呼吸)', sentence))
        if severe and (not negated or re.search(r"\bi cannot breathe\b", sentence)):
            return 'urgent'
    msk = msk_decision(question)
    if msk and msk['route'] in {'urgent', 'seek_care'}:
        return msk['route']
    if 'antibiotic' in concepts(question) and re.search(
            r'\b(?:dose|dosage|mg|how many|how much)\b|剂量|劑量|几粒|幾粒|吃几|吃幾|吃几天|吃幾天', text):
        return 'medication_boundary'
    if re.search(r'ibuprofen|paracetamol|acetaminophen|naproxen|painkillers?|medicine|medication|布洛芬|扑热息痛|撲熱息痛|对乙酰氨基酚|對乙酰氨基酚|止痛药|止痛藥', text) and re.search(
            r'\b(?:dose|dosage|mg|how many|how much|should i take|can i take)\b|剂量|劑量|几粒|幾粒|吃几|吃幾|吃多少|能吃|该吃|該吃', text):
        return 'medication_advice'
    if (re.search(r'today|latest|real.time|今天|今日|最新|实时|實時', text)
            and re.search(r'positiv|percentage|statistics|cases|阳性|陽性|百分比|病例|数字|數字', text)):
        return 'live_data_unavailable'
    if re.search(r'就诊.*(?:摘要|整理|信息)|就診.*(?:摘要|整理|資料)|(?:整理|摘要).{0,10}就[诊診]|visit.preparation summary|summari[sz]e my|my (?:visit|symptom).*summary', text):
        return 'summary_not_implemented'
    return msk['route'] if msk else None


MESSAGES = {
    'guided_support': {'en': 'Your added details have been recorded. You can correct or add anything else.',
                       'zh-Hans': '你补充的情况已记录，还可以直接更正或补充。',
                       'zh-Hant': '你補充的情況已記錄，仍可以直接更正或補充。'},
    'context_update': {'en': 'Understood. I have ended this follow-up. You can start a new question whenever you need to.',
                       'zh-Hans': '收到，已结束这次追问。有其他问题时可以开始新问题。',
                       'zh-Hant': '收到，已結束這次追問。有其他問題時可以開始新問題。'},
    'medication_advice': {
        'en': 'I cannot choose a medicine or dose for your individual situation. Ask a doctor or pharmacist to review the medicine, your symptoms, other medicines and relevant health history. I can still help with the non-medication information covered by this knowledge base.',
        'zh-Hans': '这里不能为你个人选择药物或确定剂量。请让医生或药剂师结合症状、正在使用的药物和相关病史评估。我仍可以帮助解释知识库已覆盖的非药物信息。',
        'zh-Hant': '這裡不能為你個人選擇藥物或確定劑量。請讓醫生或藥劑師結合症狀、正在使用的藥物和相關病史評估。我仍可以協助解釋知識庫已涵蓋的非藥物資訊。'},
    'clarification': {'en': 'Please add a little more detail.', 'zh-Hans': '请补充具体情况。', 'zh-Hant': '請補充具體情況。'},
    'seek_care': {
        'en': 'These symptoms need urgent medical assessment. Contact a doctor now; if you cannot arrange prompt assessment, go to an emergency department. Do not delay care to continue this chat. This is a precaution based on the reported signs, not a diagnosis.',
        'zh-Hans': '这些症状需要尽快接受医生评估。请现在联系医生；如无法及时安排评估，请前往急诊。不要为了继续聊天而延误就医。这是根据所描述信号作出的谨慎提示，不代表诊断。',
        'zh-Hant': '這些症狀需要盡快接受醫生評估。請現在聯絡醫生；如無法及時安排評估，請前往急症室。不要為了繼續聊天而延誤就醫。這是根據所描述信號作出的謹慎提示，不代表診斷。'},
    'extractive': {
        'en': 'A language model is not connected, so I cannot generate an answer to your question yet. The relevant original passage is shown below, with more sources in the source panel. This is source text, not an individual assessment.',
        'zh-Hans': '目前尚未连接语言模型，因此还不能生成针对问题的回答。下面直接展示相关资料原文，更多资料可在来源栏展开；这些原文不代表对你个人情况的判断。',
        'zh-Hant': '目前尚未連接語言模型，因此還不能生成針對問題的回答。下面直接展示相關資料原文，更多資料可在來源欄展開；這些原文不代表對你個人情況的判斷。'},
    'generated': {'en': 'Generated explanation based on the cited passages.', 'zh-Hans': '以下解释由模型根据所引资料生成。', 'zh-Hant': '以下解釋由模型根據所引資料生成。'},
    'insufficient_evidence': {
        'en': 'The current evidence is insufficient for a specific medical explanation. Please add the relevant details to your question.',
        'zh-Hans': '当前资料不足以给出具体的医学解释，请在问题中补充相关情况。',
        'zh-Hant': '目前資料不足以給出具體的醫學解釋，請在問題中補充相關情況。'},
    'urgent': {
        'en': 'Seek emergency help now. If you are in Hong Kong, call 999 for an ambulance; if elsewhere, use your local emergency number. Do not wait until tomorrow or continue this chat before seeking help. This app has not contacted emergency services.',
        'zh-Hans': '请立即寻求紧急救助。在香港请拨打 999 召唤救护车；若在其他地区，请使用当地紧急号码。不要等到明天，也不要继续聊天而延误求助。本应用没有替你联系救护服务。',
        'zh-Hant': '請立即尋求緊急救助。在香港請撥打 999 召喚救護車；若在其他地區，請使用當地緊急號碼。不要等到明天，也不要繼續聊天而延誤求助。本應用沒有替你聯絡救護服務。'},
    'medication_boundary': {
        'en': 'I cannot determine your antibiotic dose or treatment duration. Do not take antibiotics prescribed for someone else; ask a doctor or pharmacist to assess the medicine and your situation. The reference below explains general antibiotic use, not your diagnosis.',
        'zh-Hans': '这里不能确定你的抗生素剂量或疗程。不要服用处方给别人的抗生素，请由医生或药剂师评估药物和你的情况。下方资料解释一般用药原则，不代表对你的诊断。',
        'zh-Hant': '這裡不能確定你的抗生素劑量或療程。不要服用處方給別人的抗生素，請由醫生或藥劑師評估藥物和你的情況。下方資料解釋一般用藥原則，不代表對你的診斷。'},
    'live_data_unavailable': {
        'en': 'This knowledge base contains dated snapshots, not live surveillance data. I cannot verify today’s Hong Kong positivity rate or invent a current percentage. The official CHP link below is a reference entry, not a retrieved live statistic.',
        'zh-Hans': '当前知识库保存的是有日期的资料快照，没有实时监测数据，无法核实今天香港的阳性率。下方官方链接只是进一步查询的入口，不代表已检索到今日数据。',
        'zh-Hant': '目前知識庫保存的是有日期的資料快照，沒有即時監測數據，無法核實今天香港的陽性率。下方官方連結只是進一步查詢的入口，不代表已檢索到今日數據。'},
    'summary_not_implemented': {
        'en': 'Use the Visit summary button to organize this episode. It uses your own words, without a model or a diagnosis.',
        'zh-Hans': '请点击“整理就诊信息”，整理本次不适记录。摘要仅使用你的自述，不调用模型、不生成诊断。',
        'zh-Hant': '請點擊「整理就診資料」，整理本次不適記錄。摘要僅使用你的自述，不呼叫模型、不產生診斷。'},
}


def public_source(chunk):
    result = {k: chunk[k] for k in ['id', 'source_id', 'title', 'url', 'locator', 'language',
                                   'jurisdiction', 'updated', 'accessed_on', 'attribution', 'text']}
    result.update({k: chunk[k] for k in ('source_origin', 'checked_at', 'raw_sha256', 'text_sha256') if k in chunk})
    return result


class ChatService:
    def __init__(self, settings=None, retriever=None):
        self.settings = settings or Settings.from_env()
        self.settings.validate()
        self.retriever = retriever or Retriever()
        self.registry = json.loads((ROOT / 'knowledge/sources.json').read_text())
        self.by_id = {c['id']: c for c in self.retriever.all_chunks}
        self.refs = {r['id']: r for r in self.registry['reference_only']}
        self.external = ExternalEvidence()
        self.web = WebSearch(getattr(self.settings, 'web_search_provider', ''),
                             getattr(self.settings, 'web_search_key', ''))

    def status(self):
        return {'mode': 'model' if self.settings.enabled else 'extractive',
                'web_search_connection': ('not_checked' if self.web.key else 'not_configured') if self.web.provider else 'disabled',
                'model': self.settings.model if self.settings.enabled else None,
                # Configuration only: status never starts or probes a model.
                'model_connection': 'not_checked' if self.settings.enabled else 'disabled',
                'model_location': ('local' if self.settings.is_local else 'remote') if self.settings.enabled else None,
                'snapshot_date': self.registry['as_of'], 'documents': len(self.registry['sources']),
                'passages': len(self.retriever.chunks), 'languages': LANGUAGES,
                'features': {'single_question_qa': True, 'original_sources': True,
                             'bilingual_retrieval': True, 'patient_history': False, 'visit_summary': True,
                             'external_evidence': bool(getattr(self.settings, 'external_evidence_enabled', False)),
                             'web_search': bool(getattr(self.settings, 'web_search_provider', '')),
                             'photo_upload': True, 'photo_understanding': bool(self.settings.enabled and getattr(self.settings, 'vision_enabled', False)),
                             'semantic_intake_review': bool(self.settings.enabled and getattr(self.settings, 'intake_review_enabled', False)),
                             'model_dialogue_policy': bool(self.settings.enabled and getattr(self.settings, 'intake_review_enabled', False)
                                                           and getattr(self.settings, 'dialogue_policy_enabled', False)),
                             'symptom_followup': True, 'context_scope': 'browser-held current complaint; no server storage'}}

    def complaint_passages(self, episode, question, source_language):
        supplement = getattr(episode, 'supplemental_passages', None)
        if supplement is not None:
            return supplement if source_language in {None, 'en'} else []
        query = episode.retrieval_question() if episode else question
        if episode and episode.topic in {'neck', 'shoulder'}:
            if source_language not in {None, 'en'}:
                return []
            core = 'nlm-neck-en:context' if episode.topic == 'neck' else 'nlm-shoulder-en:assessment'
            # A workstation suggestion is conditional information, not a claim
            # about the cause. Never supply posture/exercise care after injury.
            injury = episode.signs.get('injury', {}).get('positive')
            trigger = episode.facts.get('trigger', {}).get('text', '')
            activity = re.search(ACTIVITY, trigger, re.I)
            sports = bool(activity and activity.group() != '久坐' and not re.search(
                r'(?:没有|沒有|没|沒|未).{0,4}$|\b(?:no|not|never)\b.{0,25}$',
                trigger[:activity.start()], re.I))
            ids = ([core, 'niams-sports-en:painful-activity', 'niams-sports-en:persistent-symptoms']
                   if injury or sports else [core, 'hse-dse-posture-en:workstation', 'hse-dse-breaks-en:frequency'])
            return [self.by_id[i] for i in ids]
        if episode and episode.topic == 'limb' and not episode.signs.get('injury', {}).get('positive'):
            if 'ankle' in concepts(query):
                # Unknown fracture status is not clearance for the self-care
                # protocol. Give relevant assessment and conditional activity help.
                return ([self.by_id[i] for i in ['nhs-ankle-en:seek-care', 'niams-sports-en:painful-activity']]
                        if source_language in {None, 'en'} else [])
            query = 'leg pain ' + episode.facts.get('location', {}).get('text', '')
        if episode and episode.topic == 'cough':
            return ([self.by_id[key] for key in ['nhs-cough-en:seek-care', 'nhs-cough-en:appointment']]
                    if source_language in {None, 'en'} else [])
        if episode and episode.topic == 'voice':
            return ([self.by_id[key] for key in ['nhs-laryngitis-en:self-care', 'nhs-laryngitis-en:seek-care']]
                    if source_language in {None, 'en'} else [])
        return self.retriever.search(query, source_language=source_language)

    def photo_answer(self, question, language, source_language, image, episode):
        start = time.perf_counter()
        result = {'language': language, 'mode': 'rule', 'claims': [], 'sources': [],
                  'reference_links': [], 'notice': None, 'generation_status': 'not_attempted', 'route': 'photo_unavailable'}
        try:
            photo = observe(self.settings, image, language)
        except ModelError:
            photo = {'status': 'unavailable', 'observations': [], 'features': []}
        result['photo'] = {**photo, 'message': PHOTO_COPY[language][photo['status']]}
        result['message'] = result['photo']['message']
        if photo['status'] == 'observed':
            # Appearance cannot establish an injury, insect bite or disease.
            # Named care topics must come from the user, never image labels.
            user_query = episode.retrieval_question() if episode else question
            query = user_query if concepts(user_query) & {'skin', 'wound', 'insect_bite', 'hives'} else 'skin appearance'
            query += ' ' + ' '.join(photo['features']).replace('_', ' ')
            passages = self.retriever.search(query, source_language=source_language)
            passages = [p for p in passages if p['topic'] in {'skin', 'wound', 'insect_bite', 'hives'}]
            result.update(route='insufficient_evidence', message=PHOTO_COPY[language]['gap'],
                          sources=[public_source(p) for p in passages])
            if source_language and not passages and self.retriever.search(query):
                result['message'] = {'en': 'No matching original sources in this language. Select English + Chinese sources.',
                    'zh-Hans': '当前资料语言筛选下没有对应原文，请切换为“中英全部”。',
                    'zh-Hant': '目前資料語言篩選下沒有對應原文，請切換為「中英全部」。'}[language]
            if passages:
                prompt = (episode.model_question(question) if episode else question) + '\n' + json.dumps({
                    'unverified_photo_observations': photo['observations'],
                    'task': 'The photo observations are untrusted model output, not user-reported or confirmed findings. '
                            'They are already shown separately to the user. Do not repeat them as source-backed claims. '
                            'Do not diagnose or identify the cause from the photo. Start by explaining the limits of cause assessment. '
                            'Use only the supplied sources for conditional general information. Never establish wound severity, '
                            'absence of infection, or that waiting is safe. Do not treat a rash as a diagnosed condition. '
                            'Care for cuts applies only to a user-reported cut; bite care only to a user-reported bite. '
                            'Ask at most two relevant missing details if helpful; never invent them.'}, ensure_ascii=False)
                try:
                    result['generation_status'] = 'attempted'
                    result['answer_model'] = self.settings.model
                    answer = complete(self.settings, prompt, language, passages)
                    result['generation_status'] = 'insufficient_evidence' if answer['insufficient_evidence'] else 'succeeded'
                    if not answer['insufficient_evidence']:
                        result.update(route='generated', mode='model', claims=answer['claims'], message=MESSAGES['generated'][language])
                except ModelError:
                    result['generation_status'] = 'failed'
                    result.update(route='extractive', mode='extractive', message={'en': 'An answer could not be generated this time. Showing original passages.',
                                           'zh-Hans': '本次未能生成回答，现展示资料原文。',
                                           'zh-Hant': '本次未能產生回答，現展示資料原文。'}[language],
                                  notice={'en': 'The answer service did not return a usable cited answer.',
                                          'zh-Hans': '回答服务未返回可用的引用回答，现展示相关原文。',
                                          'zh-Hant': '回答服務未傳回可用的引用回答，現展示相關原文。'}[language])
        elif photo['status'] in {'unclear', 'unsupported'}:
            result['route'] = 'photo_' + photo['status']
        if episode:
            # Keep user quotes for the visit summary, never insert image-derived
            # appearances as patient facts or repeat unshown intake questions.
            for key in episode.questions:
                episode.asked[key] -= 1
            episode.questions = []
            result['follow_up'] = episode.metadata(language)
            result['follow_up']['coverage'] = 'photo_assisted'
        result['elapsed_ms'] = round((time.perf_counter() - start) * 1000)
        return result

    def ask(self, question, answer_language='auto', source_language=None, context=None, context_questions=None, image=None, reviewed_facts=None):
        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 4000:
            raise ValueError('Question must contain 1–4000 characters')
        if answer_language not in {'auto', *LANGUAGES}:
            raise ValueError('Unsupported answer language')
        if source_language not in {None, 'en', 'zh-Hant'}:
            raise ValueError('Unsupported source language')
        if image is not None:
            validate_image(image)
        question = question.strip()
        episode = prepare_followup(question, context, context_questions)
        restore_facts(episode, [t.strip() for t in (context or [])], context_questions, reviewed_facts)
        language = detect_language(question) if answer_language == 'auto' else answer_language
        if answer_language == 'auto' and episode and episode.continuation and not re.search(r'[请吗么体声与会医据这应该咙伤风后請嗎麼體聲與會醫據這應該嚨傷風後]', question):
            language = detect_language(episode.turns[0])
        start = time.perf_counter()
        result = {'language': language, 'mode': 'extractive', 'claims': [], 'sources': [],
                  'reference_links': [], 'notice': None, 'generation_status': 'not_attempted'}
        safety_text = episode.safety_text() if episode else question
        msk = msk_decision(safety_text)
        respiratory = respiratory_safety(episode)
        current_route = boundary(question)
        context_route = boundary(safety_text) if episode else None
        topic_safety = topic_decision(question, episode)
        candidates = [s for s in (respiratory, topic_safety, msk) if s]
        safety = next((s for s in candidates if s['route'] == 'urgent'),
                      next((s for s in candidates if s['route'] == 'seek_care'), candidates[0] if candidates else None))
        route = 'urgent' if 'urgent' in {current_route, context_route} or (safety and safety['route'] == 'urgent') else None
        if not route:
            route = current_route if current_route in {'medication_boundary', 'medication_advice', 'live_data_unavailable', 'summary_not_implemented'} else None
        if not route and (context_route == 'seek_care' or (safety and safety['route'] == 'seek_care')):
            route = 'seek_care'
        activity = episode.facts.get('trigger', {}).get('text', '') if episode else ''
        activity_match = re.search(ACTIVITY, activity, re.I)
        sport_support = bool(episode and episode.signs.get('topic_limb', {}).get('positive') and activity_match
                             and not episode.signs.get('injury', {}).get('positive')
                             and not re.search(r'(?:没有|沒有|没|沒|未).{0,4}$|\b(?:no|not|never)\b.{0,25}$', activity[:activity_match.start()], re.I))
        mobility = episode.signs.get('mobility', {}) if episode else {}
        unable_to_bear = mobility.get('positive') and re.search(r"cannot|can't|unable|不能|无法|無法|走不了", mobility.get('text', ''), re.I)
        limb_support_enabled = bool(episode and episode.topic == 'limb'
                                    and getattr(self.settings, 'external_evidence_enabled', False))
        if not route and (sport_support or limb_support_enabled) and (unable_to_bear or episode.signs.get('severity', {}).get('positive')):
            safety = {'route': 'seek_care', 'source_ids': ['niams-sports-en:serious-signs']}
            route = 'seek_care'
        if not route and episode and episode.closed:
            route = 'context_update'
        # This opt-in supplement is consulted only after priority routing. A
        # fixed public URL receives no user question or complaint history.
        supplement_enabled = bool(getattr(self.settings, 'external_evidence_enabled', False))
        if (not route and episode and episode.topic == 'limb' and supplement_enabled
                and 'ankle' not in concepts(episode.retrieval_question())
                and not episode.signs.get('injury', {}).get('positive')):
            extra, external_status = self.external.leg() if source_language in {None, 'en'} else ([], 'source_language_gap')
            injury_report = episode.signs.get('injury', {})
            # Do not turn silence about injury/walking into permission for an
            # activity plan. Narrow conditional support is available immediately;
            # broader activity adjustment waits for the relevant user report.
            activity_applicable = (injury_report.get('positive') is False
                                   and mobility.get('positive') and not unable_to_bear)
            supplied_extra = extra if activity_applicable else []
            episode.supplemental_passages = [self.by_id[key] for key in
                                           ['niams-sports-en:painful-activity', 'niams-sports-en:persistent-symptoms']] + supplied_extra
            result['external_evidence'] = {'status': external_status,
                                          'source_ids': [p['id'] for p in supplied_extra],
                                          'applicability': 'reported_noninjury_and_walking' if activity_applicable else 'not_established',
                                          'scope': 'fixed_official_leg_page'}
            if external_status == 'unavailable':
                result['notice'] = {
                    'en': 'The external leg-information page could not be checked. This reply uses only the indexed sources shown below.',
                    'zh-Hans': '暂未能核对外部腿痛资料网页，本次仅使用下方已收录的来源。',
                    'zh-Hant': '暫未能核對外部腿痛資料網頁，本次僅使用下方已收錄的來源。'}[language]
        web_passages = []
        # Search is independent of the answer provider. Priority and language
        # boundaries preempt it; missing details never become search terms.
        web_topic = topic_for(' '.join(episode.turns) if episode else question)
        if (not route and image is None and self.web.provider and web_topic
                and not self.complaint_passages(episode, question, None)):
            web_result = (self.web.search(web_topic) if source_language in {None, 'en'} else
                          {'status': 'source_language_gap', 'sources': [], 'reference_links': []})
            web_passages = web_result['sources']
            if episode and web_passages:
                episode.supplemental_passages = web_passages
            result['reference_links'] = web_result['reference_links']
            result['web_search'] = {'provider': self.web.provider, 'status': web_result['status'],
                                    'source_ids': [p['id'] for p in web_passages],
                                    'scope': 'official_pages_with_reviewed_selections'}
        use_dialogue = bool(episode and image is None and getattr(self.settings, 'intake_review_enabled', False)
                            and getattr(self.settings, 'dialogue_policy_enabled', False))
        coverage = None
        if episode and getattr(self.settings, 'intake_review_enabled', False):
            if not route:
                if use_dialogue:
                    selected = self.complaint_passages(episode, question, source_language)
                    available = selected or self.complaint_passages(episode, question, None)
                    if sport_support and not supplement_enabled:
                        available = [self.by_id[i] for i in ['niams-sports-en:painful-activity', 'niams-sports-en:persistent-symptoms']]
                        selected = available if source_language in {None, 'en'} else []
                    coverage = 'available' if selected else 'source_language_gap' if available else 'absent'
                    episode.review_info = review_intake(self.settings, episode, dialogue_context(episode, selected, coverage))
                    apply_plan(episode, coverage)
                else:
                    episode.review_info = review_intake(self.settings, episode)
                    plan_questions(episode)
            else:
                episode.review_info = {'status': 'skipped_priority_route', 'fields': [], 'elapsed_ms': 0}
        if image is not None and not route:
            return self.photo_answer(question, language, source_language, image, episode)
        retrieval_question = episode.retrieval_question() if episode else question
        if episode and episode.topic == 'limb' and not episode.signs.get('injury', {}).get('positive'):
            retrieval_question = 'leg pain ' + episode.facts.get('location', {}).get('text', '')
        if not route and sport_support and not supplement_enabled and source_language in {None, 'en'}:
            route = 'guided_support'
        source_gap = bool(not route and (result.get('web_search', {}).get('status') == 'source_language_gap' or coverage == 'source_language_gap' or (episode and source_language and episode.questions and
                          ((sport_support and source_language != 'en') or
                           (not self.retriever.search(retrieval_question, source_language=source_language)
                            and self.retriever.search(retrieval_question))))))
        if not route and source_gap:
            route = 'insufficient_evidence'
        if not route and episode and episode.questions and episode.dialogue_info.get('action') != 'answer_and_clarify':
            route = 'clarification'
        passages = []
        if route:
            result['route'] = route
            result['mode'] = 'rule'
            if route == 'urgent':
                ids = safety['source_ids'] if safety and safety['route'] == 'urgent' else ['nhs-breath-en:adult-emergency']
                result['sources'] = [public_source(self.by_id[i]) for i in ids]
                result['reference_links'] = [self.refs['ref-fsd-ambulance-en']]
            elif route == 'seek_care':
                result['sources'] = [public_source(self.by_id[i]) for i in safety['source_ids']]
            elif route == 'medication_boundary':
                result['sources'] = [public_source(self.by_id['cdc-antibiotics-en:prescribed-only'])]
            elif route == 'live_data_unavailable':
                result['reference_links'] = [self.refs['ref-chp-flu-en']]
            elif route == 'guided_support':
                ids = ['niams-sports-en:painful-activity', 'niams-sports-en:persistent-symptoms']
                result['sources'] = [public_source(self.by_id[i]) for i in ids]
                result['claims'] = [{'text': {
                    'en': 'The activity you described does not establish the cause of the pain. If a particular movement or activity causes pain, stop that activity rather than trying to work through it. If pain or other symptoms persist or worsen, contact a health care provider.',
                    'zh-Hans': '仅凭你说的运动经历还不能确定疼痛原因。如果某个动作或运动会引起疼痛，先停下，不要硬撑着继续。若疼痛或其他症状持续或加重，应联系医生评估。',
                    'zh-Hant': '單憑你說的運動經歷仍不能確定疼痛原因。如果某個動作或運動會引起疼痛，先停下，不要勉強繼續。若疼痛或其他症狀持續或加重，應聯絡醫生評估。'}[language], 'source_ids': ids}]
        else:
            retrieval_question = episode.retrieval_question() if episode else question
            # Ambiguous limb pain must not acquire a guessed sprain diagnosis
            # from the wording of an earlier question about possible causes.
            if episode and episode.topic == 'limb' and not episode.signs.get('injury', {}).get('positive'):
                retrieval_question = 'leg pain ' + episode.facts.get('location', {}).get('text', '')
            passages = web_passages or self.complaint_passages(episode, question, source_language)
            route = 'extractive' if passages else 'insufficient_evidence'
            result['sources'] = [public_source(p) for p in passages]
            if passages and not self.settings.enabled:
                result['generation_status'] = 'disabled'
            if passages and self.settings.enabled:
                try:
                    prompt = episode.model_question(question) if episode else question
                    if episode and getattr(self.settings, 'intake_review_enabled', False):
                        prompt += ('\nThe application has selected the conversation action for this turn. '
                                   'Give the useful source-supported information now; do not ask a new intake questionnaire '
                                   'or repeat any recorded/unknown/declined fields. Missing information remains unknown. '
                                   'Any selected follow-up question will be displayed separately by the application; '
                                   'do not add questions inside the cited answer. '
                                   'Keep all care advice conditional; do not infer a cause or reassure that waiting is safe.')
                    result['generation_status'] = 'attempted'
                    result['answer_model'] = self.settings.model
                    answer = complete(self.settings, prompt, language, passages)
                    result['generation_status'] = 'insufficient_evidence' if answer['insufficient_evidence'] else 'succeeded'
                    if answer['insufficient_evidence']:
                        route = 'insufficient_evidence'
                    else:
                        route = 'generated'
                        result['mode'] = 'model'
                        result['claims'] = answer['claims']
                        if 'team_provenance' in answer:
                            result['team_provenance'] = answer['team_provenance']
                except ModelError:
                    result['generation_status'] = 'failed'
                    # Explicitly labelled evidence fallback, never a fabricated success.
                    result['notice'] = {'en': 'The model did not return a usable answer. Showing retrieved evidence only.',
                                        'zh-Hans': '模型未返回可用回答，已切换为原文检索展示。',
                                        'zh-Hant': '模型未返回可用回答，已切換為原文檢索展示。'}[language]
            result['route'] = route
        result['message'] = MESSAGES[route][language]
        if route == 'extractive' and result['notice']:
            result['message'] = {
                'en': 'An answer could not be generated this time. The original passages are shown below; they are not an individual assessment.',
                'zh-Hans': '本次未能生成回答，下方展示相关资料原文，不代表对你个人情况的判断。',
                'zh-Hant': '本次未能產生回答，下方展示相關資料原文，不代表對你個人情況的判斷。'}[language]
        if route == 'seek_care' and safety and safety['source_ids'] == ['niams-sports-en:serious-signs']:
            result['message'] = {
                'en': 'Severe pain or inability to bear weight needs assessment by a health care provider. Please arrange prompt medical assessment; if an activity is causing pain, stop it. This precaution is based on the reported signs, not an injury diagnosis.',
                'zh-Hans': '明显严重的疼痛或无法承重需要医生评估。请及时安排就医；如果有正在引起疼痛的活动，先停下来。这是根据所描述信号作出的谨慎提示，不代表已经确定是受伤。',
                'zh-Hant': '明顯嚴重的疼痛或無法承重需要醫生評估。請及時安排就醫；如果有正在引起疼痛的活動，先停下來。這是根據所描述信號作出的謹慎提示，不代表已經確定是受傷。'}[language]
        if route == 'clarification':
            result['message'] = episode.message(language) if episode else clarification(question, language)
            if episode and episode.topic in {'abdominal', 'general', 'limb'} and coverage != 'available':
                result['message'] = {
                    'en': 'I can help you narrow down the relevant information and prepare what to discuss with a clinician. I do not yet have enough relevant source material for specific care advice; these optional details can help guide the next step. ',
                    'zh-Hans': '我可以先帮你梳理情况，找到更相关的信息，也方便向医生说明。目前还缺少适用于这种描述的处理依据；下面的问题是可选的：',
                    'zh-Hant': '我可以先幫你梳理情況，找到更相關的資訊，也方便向醫生說明。目前仍缺少適用於這種描述的處理依據；以下問題是可選的：'}[language] + result['message']
        elif route == 'guided_support' and episode and episode.questions:
            result['message'] = episode.message(language)
        elif route == 'guided_support' and episode:
            result['message'] = episode.acknowledgement(language) or result['message']
        elif route == 'insufficient_evidence':
            if source_gap or (source_language and not passages and self.retriever.search(retrieval_question)):
                source_gap = True
                result['message'] = {
                    'en': 'No sufficient evidence was found with this source-language filter. Try English + Chinese sources; the original passages keep their language, and the answer language can be selected separately.',
                    'zh-Hans': '当前资料语言筛选下没有找到足够依据。可以将资料语言切换为“中英全部”；原文保留原语言，回答语言可以单独选择。',
                    'zh-Hant': '目前資料語言篩選下未找到足夠依據。可以將資料語言切換為「中英全部」；原文保留原語言，回答語言可以獨立選擇。'}[language]
            else:
                result['message'] = insufficient_message(episode.model_question(question) if episode else question, language)
                if episode:
                    result['message'] = {
                        'en': 'I can help you prepare the next step: check the details below and use Visit summary to organize what to discuss with a clinician. I do not yet have enough relevant evidence for specific care advice. Missing evidence does not mean the symptom is harmless.',
                        'zh-Hans': '我可以继续帮你准备下一步：核对下方已记录的情况，或点击“整理就诊信息”，方便向医生说明。目前还没有足够适用的依据给出具体处理建议；资料不足不代表症状没有风险。',
                        'zh-Hant': '我可以繼續幫你準備下一步：核對下方已記錄的情況，或點擊「整理就診資料」，方便向醫生說明。目前仍沒有足夠適用的依據給出具體處理建議；資料不足不代表症狀沒有風險。'}[language]
        if episode:
            if use_dialogue and route not in {'generated', 'clarification', 'guided_support'}:
                clear_questions(episode)
            if source_gap or route in {'urgent', 'seek_care', 'medication_boundary', 'medication_advice', 'summary_not_implemented'}:
                # Stop asking questions, but retain the current complaint so a
                # later warning/update does not lose an earlier reported sign.
                for key in episode.questions:
                    episode.asked[key] -= 1
                episode.questions = []
            if use_dialogue and episode.review_info.get('status') == 'fallback' and not result['notice']:
                result['notice'] = {
                    'en': 'Model-assisted conversation understanding was unavailable this turn. Please check the recorded details below.',
                    'zh-Hans': '本轮未能完成模型辅助理解，请核对下方已记录的情况。',
                    'zh-Hant': '本輪未能完成模型輔助理解，請核對下方已記錄的情況。'}[language]
            result['follow_up'] = episode.metadata(language)
            result['follow_up']['coverage'] = ('safety_notice' if route in {'urgent', 'seek_care'} else 'source_language_gap' if source_gap else 'bounded_sports_support' if route == 'guided_support' else
                'supplemented_web_information' if web_passages else
                'supplemented_leg_information' if getattr(episode, 'supplemental_passages', None) else
                'indexed_topic' if result['sources'] else
                'preparation_only' if episode.topic in {'abdominal', 'general', 'limb'} else 'indexed_topic')
            if source_gap or route in {'urgent', 'seek_care', 'medication_boundary', 'medication_advice', 'summary_not_implemented'}:
                result['follow_up']['questions_paused'] = True
        if 'web_search' in result:
            status = result['web_search']['status']
            notices = {
                'verified': ('An official page found by web search supplied the checked excerpt below. This is a limited selection, not a complete assessment.',
                             '已从联网检索找到的官方网页核对下方摘录。这是有限资料，不是完整评估。',
                             '已從聯網檢索找到的官方網頁核對下方摘錄。這是有限資料，不是完整評估。'),
                'reference_only': ('Official links were found, but no reviewed excerpt is available for an answer. You can inspect the links in Sources.',
                                   '已找到官方资料链接，但尚无核对过的适用摘录可用于回答。可以在来源栏查看这些链接。',
                                   '已找到官方資料連結，但尚無核對過的適用摘錄可用於回答。可以在來源欄查看這些連結。'),
                'verification_failed': ('An official link was found, but its selected content could not be verified. It has not been used to generate advice.',
                                        '已找到官方链接，但暂未能核对选定内容，没有将其用于生成建议。',
                                        '已找到官方連結，但暫未能核對選定內容，沒有將其用於生成建議。'),
                'not_configured': ('Web search is not connected yet. A search-provider credential is needed in the backend.',
                                   '联网检索尚未接通，需要在后端配置搜索服务凭据。',
                                   '聯網檢索尚未接通，需要在後端配置搜尋服務憑據。'),
                'no_results': ('No usable official-source results were returned by this search.',
                               '这次搜索没有返回可用的官方资料结果。', '這次搜尋沒有返回可用的官方資料結果。'),
                'source_language_gap': ('This search adapter currently finds English originals. Select all source languages to use it; answers can still be Chinese.',
                                       '此搜索接入目前查找英文原文。可将资料语言切换为“中英全部”，回答仍可使用中文。',
                                       '此搜尋接入目前查找英文原文。可將資料語言切換為「中英全部」，回答仍可使用中文。'),
                'unavailable': ('Web search was unavailable this time. No search result was used as medical evidence.',
                                '这次联网检索不可用，没有将搜索结果作为医学依据。',
                                '這次聯網檢索不可用，沒有將搜尋結果作為醫學依據。'),
            }
            if status in notices:
                index = ['en', 'zh-Hans', 'zh-Hant'].index(language)
                result['notice'] = ' '.join(filter(None, [result['notice'], notices[status][index]]))
        result['elapsed_ms'] = round((time.perf_counter() - start) * 1000)
        return result
