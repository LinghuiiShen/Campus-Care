"""Source-linked, template-only visit preparation. No model calls or storage."""
import hashlib
import json
import re

from .followup import (LABELS, PATTERNS, TOPICS, MAX_CONTEXT_CHARS,
                       MAX_CONTEXT_TURNS, prepare, validate_context,
                       validate_question_history, topic_of)
from .intake_review import validate_patches


COPY = {
    'zh-Hans': {
        'title': '就诊准备摘要', 'notice': '仅整理本次对话中的用户自述，请核对后使用；不是诊断、病历或医疗评估。原话保持原语言。',
        'facts': '当前已记录的情况', 'missing': '尚未明确的项目', 'originals': '本次用户原话（含更正前记录，仅供核对）',
        'limited': '本次记录已达到对话收集上限。摘要只包含当前保留的用户消息，不代表信息完整。',
        'reported': '用户自述', 'unknown': '尚不清楚', 'declined': '选择不回答', 'unresolved': '待确认', 'absent': '未提供',
        'turn': '用户消息', 'empty': '暂没有可整理的本次不适记录，请先描述情况。',
    },
    'zh-Hant': {
        'title': '就診準備摘要', 'notice': '僅整理本次對話中的使用者自述，請核對後使用；不是診斷、病歷或醫療評估。原話保留原語言。',
        'facts': '目前已記錄的情況', 'missing': '尚未明確的項目', 'originals': '本次使用者原話（含更正前記錄，僅供核對）',
        'limited': '本次記錄已達對話收集上限。摘要僅包含目前保留的使用者訊息，不代表資料完整。',
        'reported': '使用者自述', 'unknown': '尚不清楚', 'declined': '選擇不回答', 'unresolved': '待確認', 'absent': '未提供',
        'turn': '使用者訊息', 'empty': '暫沒有可整理的本次不適記錄，請先描述情況。',
    },
    'en': {
        'title': 'Visit preparation summary', 'notice': 'User-reported information from this episode only. Review before use; this is not a diagnosis, medical record or assessment. Quotations keep their original language.',
        'facts': 'Currently recorded information', 'missing': 'Information not confirmed', 'originals': 'User messages (includes earlier, superseded reports; for checking only)',
        'limited': 'This episode reached the collection limit. Only retained user messages are included; the summary is not a complete history.',
        'reported': 'User reported', 'unknown': 'Unknown', 'declined': 'Declined', 'unresolved': 'Not confirmed', 'absent': 'Not provided',
        'turn': 'User message', 'empty': 'No current complaint is available to summarize. Describe the situation first.',
    },
}


def _validate_turns(turns):
    # Mirror /api/ask: six prior turns plus the final accepted current turn.
    if not isinstance(turns, list) or not 1 <= len(turns) <= MAX_CONTEXT_TURNS + 1:
        raise ValueError('Summary requires one to seven user messages')
    previous = validate_context(turns[:-1])
    current = validate_context(turns[-1:])[0]
    return previous + [current]


def _source_sentence(message, text):
    """Keep negation, uncertainty and corrections around a matched fragment."""
    for sentence in re.split(r'(?<=[。!?！？;；])|(?<!\d)\.(?!\d)', message):
        if text in sentence:
            return sentence.strip()
    return message


def _duration_value(episode, value, message):
    # The legacy extractor chooses the last duration. An explicit correction
    # like "five days, not two days" must retain the non-negated alternative.
    if not re.search(r'更正|纠正|糾正|说错|說錯|其实|其實|不是|correction|actually|\bnot\b', message, re.I):
        return value
    candidates = []
    for clause in re.split(r'[。!?！？;；,，]|\bbut\b|\band\b', message, flags=re.I):
        if topic_of(clause) not in {None, episode.topic}:
            continue
        for found in re.finditer(PATTERNS['duration'], clause, re.I):
            if not re.search(r'(?:不是|并非|並非|\bnot\b)\s*$', clause[:found.start()], re.I):
                candidates.append(found.group().strip())
    return candidates[-1] if candidates else None


def build_summary(turns, context_questions=None, language='zh-Hans', reviewed_facts=None):
    if language not in COPY:
        raise ValueError('Unsupported summary language')
    turns = _validate_turns(turns)
    history = validate_question_history(context_questions, len(turns))
    # Replay existing messages only. Never add a synthetic summary user turn.
    episode = prepare(turns[-1], turns[:-1], history[:-1] if history is not None else None)
    if episode is None:
        raise ValueError(COPY[language]['empty'])
    if reviewed_facts is not None:
        if episode.turns != turns:
            raise ValueError('Reviewed facts must belong to the retained episode')
        episode.facts.update(validate_patches({'patches': reviewed_facts}, episode))
    t = COPY[language]
    index = {'en': 0, 'zh-Hans': 1, 'zh-Hant': 2}[language]
    retained = episode.turns  # prepare may reset on a topic/person change.
    facts = []
    for key, value in episode.facts.items():
        if key not in LABELS:
            continue
        turn = value['turn']
        original, raw, fact_status = retained[turn], value['text'], value['status']
        if key == 'duration' and fact_status == 'reported' and value.get('origin') != 'semantic_review':
            raw = _duration_value(episode, raw, original)
            if raw is None:
                raw, fact_status = original, 'unresolved'
        # Keep facts compact so a symptom row does not repeat a superseded
        # duration from its older source. Preserve surrounding negation when the
        # legacy symptom/location matcher returned only the positive fragment.
        position = original.find(raw)
        prefix = original[max(0, position - 30):position] if position >= 0 else ''
        needs_context = value.get('origin') != 'semantic_review' and key in {'symptoms', 'location', 'side'} and re.search(
            r'不是|没有|沒有|不再|不|没|沒|无|無|未知|不知道|not|no longer|without|unsure|uncertain', prefix, re.I)
        text = _source_sentence(original, raw) if needs_context else raw
        if text not in original:
            text, fact_status = original, 'unresolved'
        facts.append({'id': key, 'label': LABELS[key][index], 'text': text,
                      'status': fact_status, 'status_label': t[fact_status],
                      'source_turn': turn, 'source_text': original,
                      'source_label': f"{t['turn']} {turn + 1}"})
    known = {f['id'] for f in facts}
    missing = [{'id': key, 'label': LABELS[key][index], 'status': 'missing', 'status_label': t['absent']}
               for key in TOPICS[episode.topic][1] if key not in known]
    incomplete = [{'id': f['id'], 'label': f['label'], 'status': f['status'], 'status_label': f['status_label']}
                  for f in facts if f['status'] != 'reported']
    originals = [{'turn': i, 'text': text, 'label': f"{t['turn']} {i + 1}"} for i, text in enumerate(retained)]
    fingerprint = hashlib.sha256(json.dumps([turns, history, reviewed_facts], ensure_ascii=False).encode()).hexdigest()[:16]
    limited = episode.limited or sum(map(len, retained)) > MAX_CONTEXT_CHARS
    result = {'mode': 'template', 'language': language, 'title': t['title'], 'notice': t['notice'],
              'topic_label': episode.label(language), 'facts': facts, 'missing': incomplete + missing,
              'originals': originals, 'labels': {k: t[k] for k in ['facts', 'missing', 'originals']},
              'limited': limited, 'limit_notice': t['limited'] if limited else None,
              'revision': fingerprint}
    lines = [t['title'], t['notice'], '', t['facts']]
    lines += [f"- {f['label']}: {f['text']} ({f['status_label']}; {f['source_label']})" for f in facts]
    if result['missing']:
        lines += ['', t['missing']] + [f"- {f['label']}: {f['status_label']}" for f in result['missing']]
    if limited:
        lines += ['', t['limited']]
    lines += ['', t['originals']] + [f"{f['label']}: {f['text']}" for f in originals]
    result['copy_text'] = '\n'.join(lines)
    return result
