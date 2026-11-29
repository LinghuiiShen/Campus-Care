"""Bounded clarification and explicit MSK warning routes; no diagnosis or history.

Rules cover selected expressions only. A non-match never establishes safety.
Clinical warning evidence stays separate from ordinary model retrieval.
"""
import re

from .retrieval import concepts


SELF = r"\b(?:i|my|i'm|i've|my friend|my roommate)\b|我|室友|同学|同學"
PAIN = r'\b(?:pain|painful|hurts?|aching|ache|sore)\b|痛|疼'
SWELLING = r'\b(?:swelling|swollen)\b|肿|腫'
BREATH = r'\b(?:short of breath|shortness of breath|difficulty breathing|breathless)\b|呼吸困难|呼吸困難|气短|氣短|喘不过气|喘不過氣'
CHEST = r'\bchest pain\b|胸痛|胸口痛'
INJURY = r'\b(?:sprain\w*|strain\w*|twist\w*|rolled|injur\w*|fell|fall|collision|accident)\b|扭伤|扭傷|崴|拉伤|拉傷|受伤|受傷|摔|跌|撞|车祸|車禍'
NEGATIVE_SIGN = (r'(?:chest pain|shortness of breath|short of breath|difficulty breathing|swelling|swollen|'
                 r'numbness|numb|fever|injury|injured|pain|bladder incontinence|bowel incontinence|'
                 r'loss of bladder control|loss of bowel control|胸痛|胸口痛|呼吸困难|呼吸困難|'
                 r'气短|氣短|肿胀|腫脹|肿|腫|麻木|发麻|發麻|发烧|發燒|受伤|受傷|疼痛|'
                 r'大小便失禁|尿失禁|尿不出)')


def positive_text(question):
    text = question.lower().replace('’', "'")
    # Remove only explicitly negated signs, not an entire clause containing
    # another positive sign. This is intentionally a limited language rule.
    text = re.sub(r'(?:没有|沒有|无|無)(?:双腿|雙腿|两条腿|兩條腿)(?:麻木|发麻|發麻|无力|無力|疼痛|痛)|'
                  r'(?:双腿|雙腿|两条腿|兩條腿)(?:都)?(?:不|没有|沒有)(?:麻木|发麻|發麻|疼痛|痛)', ' ', text)
    text = re.sub(r"\b(?:no|without|not|never|don't have|do not have|no longer)\s+(?:any\s+)?"
                  + NEGATIVE_SIGN + r'(?:\s*(?:or|and)\s*' + NEGATIVE_SIGN + r')*', ' ', text)
    return re.sub(r'(?:没有|沒有|并无|並無|否认|否認|无|無)(?:明显|明顯)?' + NEGATIVE_SIGN
                  + r'(?:[和及或、]*' + NEGATIVE_SIGN + r')*', ' ', text)


def decision(question):
    """Return a route plus actual supporting IDs, or no special MSK route."""
    found = concepts(question)
    if not found & {'sprain', 'knee', 'back', 'leg', 'ankle', 'neck'}:
        return None
    text = positive_text(question)
    personal = re.search(SELF, text)
    leg = bool(found & {'leg', 'knee', 'ankle'})
    injury = bool(re.search(INJURY, text))
    pain = bool(re.search(PAIN, text))
    swelling = bool(re.search(SWELLING, text))

    def result(route, ids, reason):
        return {'route': route, 'source_ids': ids, 'reason': reason}

    if personal:
        if leg and pain and swelling and re.search(BREATH + '|' + CHEST, text):
            return result('urgent', ['nhs-dvt-en:symptoms', 'nhs-dvt-en:emergency'], 'leg_emergency')
        if 'back' in found and re.search(
                r'\bboth legs\b.{0,35}\b(?:numb|weak|tingling|pain)|'
                r'\b(?:numbness|weakness|tingling|pain)\b.{0,35}\bboth legs\b|'
                r'\b(?:lost|loss of|no) (?:feeling|sensation)\b.{0,30}\b(?:genitals|anus|groin)|'
                r'\b(?:cannot|can\x27t|unable to) (?:pee|urinate)|'
                r'\b(?:lost|losing|loss of) (?:control of )?(?:my )?(?:bladder|bowel)|'
                r'\b(?:bladder|bowel) incontinence|\b(?:peeing|pooing) myself\b|'
                r'(?:双腿|雙腿|两条腿|兩條腿).{0,12}(?:麻|无力|無力|痛)|'
                r'(?:会阴|會陰|肛门|肛門|生殖器).{0,12}(?:麻木|没感觉|沒感覺)|'
                r'(?:尿不出|无法排尿|無法排尿|大小便失禁|尿失禁)|' + CHEST, text):
            return result('urgent', ['nhs-back-en:emergency'], 'back_emergency')
        if injury and re.search(
                r'\b(?:changed shape|deformed|odd angle|heard (?:a )?crack|numb|numbness|pins and needles)\b|'
                r'\b(?:foot|ankle|leg|hand|arm)\b.{0,25}\b(?:blue|grey|cold to touch)\b|'
                r'变形|變形|畸形|听到.{0,3}(?:咔|断裂)|聽到.{0,3}(?:咔|斷裂)|麻木|发麻|發麻|'
                r'(?:脚|腳|腿|手|皮肤|皮膚).{0,8}(?:发蓝|發藍|发灰|發灰|冰冷)', text):
            return result('urgent', ['nhs-sprain-en:emergency'], 'injury_emergency')
        if leg and pain and swelling and re.search(
                r'\b(?:one|1|left|right) (?:leg|calf|thigh)\b|单侧|單側|一侧|一側|一条腿|一條腿|左腿|右腿|左小腿|右小腿', text):
            return result('seek_care', ['nhs-dvt-en:symptoms', 'nhs-dvt-en:urgent'], 'leg_urgent')
        unable = re.search(r"\b(?:cannot|can't|unable to) (?:put (?:any )?weight|bear weight|walk|move my knee)|"
                           r'不能负重|不能負重|无法负重|無法負重|不能走|无法走|無法走|走不了|不能承重|无法承重|無法承重', text)
        severe = re.search(r'\b(?:very painful|severe pain|pain is getting worse|badly swollen)\b|'
                           r'剧痛|劇痛|非常痛|很痛|越来越痛|越來越痛|严重肿胀|嚴重腫脹', text)
        fever = re.search(r'\b(?:fever|shivery|very high temperature)\b|发烧|發燒|寒战|寒顫', text)
        if injury and (unable or severe or fever):
            return result('seek_care', ['nhs-sprain-en:urgent'], 'injury_urgent')
        if 'ankle' in found and (unable or severe):
            return result('seek_care', ['nhs-ankle-en:urgent'], 'ankle_urgent')
        if 'knee' in found and (unable or severe or (fever and re.search(r'\bred|hot\b|红|紅|发热|發熱', text))):
            return result('seek_care', ['nhs-knee-en:urgent'], 'knee_urgent')
        if 'back' in found and (fever or re.search(
                r'\b(?:severe pain.{0,30}sudden|sudden.{0,30}severe pain|getting worse quickly)\b|'
                r'突然.{0,8}(?:剧痛|劇痛)|(?:迅速|快速).{0,6}(?:加重|恶化|惡化)', text)):
            return result('seek_care', ['nhs-back-en:urgent'], 'back_urgent')
    # An anatomical word does not establish an acute sprain, knee condition,
    # or any other cause. Do not retrieve treatment for a guessed diagnosis.
    uncertain_injury = re.search(r'\b(?:is it|could it be|did i)\b.{0,20}\b(?:sprain|strain)|'
                                 r'(?:是不是|会不会|會不會|是否).{0,8}(?:扭伤|扭傷|拉伤|拉傷)', text)
    if found & {'leg', 'ankle'} and (not found & {'sprain', 'knee', 'back'} or uncertain_injury):
        return result('clarification', [], 'unexplained_limb')
    return None


def clarification(question, language):
    text = question.lower()
    where_known = re.search(r'calf|calves|thigh|ankle|小腿|大腿|脚踝|腳踝|足踝', text)
    duration_known = re.search(r'\b(?:hours?|days?|weeks?|yesterday|today|since)\b|昨天|今天|昨晚|刚刚|剛剛|[一二三四五六七八九十\d]+(?:天|日|周|週|小时|小時)', text)
    activity_known = re.search(INJURY + r'|\b(?:running|ran|exercise|basketball|football)\b|运动|運動|跑步|篮球|籃球|踢球', text)
    function_known = re.search(r'\b(?:can|able to) (?:walk|bear weight|put weight)|能走路|可以走路|能承重|可以承重|能负重|能負重|走路正常', text)
    swelling_known = re.search(SWELLING + r'|没肿|沒腫|没有肿|沒有腫', text)
    if where_known and duration_known and activity_known and function_known and swelling_known:
        return {'en': 'You have provided useful details about the location, timing, activity and walking. They still do not establish the cause of the pain, and the current evidence does not cover this description well enough for specific treatment advice. A clinician can assess these details and examine the painful area. Do not assume that missing evidence means it is safe to wait.',
                'zh-Hans': '你已经说明了疼痛位置、时间、活动和走路情况。这些信息仍不能确定原因，当前资料也不足以针对这类描述给出具体处理建议。可以带上这些信息请医生检查和评估；资料不足不代表可以放心等待。',
                'zh-Hant': '你已經說明了疼痛位置、時間、活動和走路情況。這些資料仍不能確定原因，目前資料也不足以針對這類描述給出具體處理建議。可以帶上這些資料請醫生檢查和評估；資料不足不代表可以放心等待。'}[language]
    questions = {
        'en': [('Where exactly does it hurt: thigh, calf, ankle or another area?', not where_known),
               ('When did it start, and did it follow an injury or exercise?' if not activity_known else 'When did the pain start?', not duration_known),
               ('Can you walk and put weight on it, and is there swelling?', True)],
        'zh-Hans': [('具体痛在大腿、小腿、脚踝还是其他位置？', not where_known),
                    ('什么时候开始的，之前有受伤或运动吗？' if not activity_known else '疼痛是什么时候开始的？', not duration_known),
                    ('现在能走路和承重吗，有没有肿胀？', True)],
        'zh-Hant': [('具體痛在大腿、小腿、腳踝還是其他位置？', not where_known),
                    ('甚麼時候開始的，之前有受傷或運動嗎？' if not activity_known else '疼痛是甚麼時候開始的？', not duration_known),
                    ('現在能走路和承重嗎，有沒有腫脹？', True)]}
    prefix = {'en': 'I need a little more detail to give relevant information; leg or ankle pain alone does not establish a sprain. ',
              'zh-Hans': '先了解具体情况，才能提供相关信息；仅凭腿痛或脚踝痛，不能直接按扭伤处理。',
              'zh-Hant': '先了解具體情況，才能提供相關資訊；僅憑腿痛或腳踝痛，不能直接按扭傷處理。'}[language]
    suffix = {'en': ' Please include the original symptom with the additional details in your next question.',
              'zh-Hans': '补充时请把原症状和这些信息一起发送。',
              'zh-Hant': '補充時請把原症狀和這些資料一起傳送。'}[language]
    return prefix + ' '.join([q for q, needed in questions[language] if needed][:2]) + suffix


def insufficient_message(question, language):
    health = re.search(r'pain|hurt|sick|symptom|medical|health|rash|nausea|diabet|stomach|tooth|teeth|vomit|痛|疼|病|不舒服|皮疹|恶心|噁心|呕吐|嘔吐', question.lower())
    if not health:
        return {'en': 'I can help with campus health information and preparing questions for a clinician. Please describe the health question you want help with; this request is outside the current evidence coverage.',
                'zh-Hans': '我可以帮助了解校园健康信息和整理就诊问题。请描述想咨询的健康问题；当前请求超出已收录资料的范围。',
                'zh-Hant': '我可以協助了解校園健康資訊和整理就診問題。請描述想諮詢的健康問題；目前請求超出已收錄資料的範圍。'}[language]
    return {'en': 'The current knowledge base does not cover this question well enough for a specific explanation or treatment recommendation. I can help you organize what to tell a clinician: include the main symptom, where it is, when it started and how it has changed in one question. A doctor can assess the cause and appropriate next steps. A gap in this knowledge base does not mean the symptom is harmless.',
            'zh-Hans': '当前知识库对这个问题的资料还不足，暂时不能给出具体的医学解释或处理建议。我可以先帮你整理就诊时要说明的情况：请在同一个问题里补充主要不适、位置、开始时间和变化，再由医生评估原因及处理方式。资料未覆盖，不代表症状没有风险。',
            'zh-Hant': '目前知識庫對這個問題的資料仍不足，暫時不能給出具體的醫學解釋或處理建議。我可以先協助整理就診時要說明的情況：請在同一個問題裡補充主要不適、位置、開始時間和變化，再由醫生評估原因及處理方式。資料未涵蓋，不代表症狀沒有風險。'}[language]
