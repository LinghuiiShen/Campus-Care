"""Bounded current-complaint collection from user turns, never a clinical assessment.

Context is supplied by the browser on each request. Nothing is persisted here.
Language patterns are limited: an unmatched sign is unknown, never absent/safe.
"""
from dataclasses import dataclass, field
import re

from .campus_support import positive_text
from .retrieval import concepts, VOICE_REPORT
from .topic_support import reported_signs

MAX_CONTEXT_TURNS = 6
MAX_CONTEXT_CHARS = 8000
MAX_QUESTION_ROUNDS = 3


def match(pattern, text):
    return re.search(pattern, text, re.I)


def validate_context(context):
    if context is None:
        return []
    if (not isinstance(context, list) or len(context) > MAX_CONTEXT_TURNS
            or any(not isinstance(t, str) or not 1 <= len(t.strip()) <= 4000 for t in context)
            or sum(len(t) for t in context) > MAX_CONTEXT_CHARS):
        raise ValueError('Context must contain at most six user messages and 8000 characters')
    return [t.strip() for t in context]


def validate_question_history(history, turns):
    if history is None:
        return None  # Backward-compatible bounded replay for older clients.
    if (not isinstance(history, list) or len(history) != turns
            or any(not isinstance(ids, list) or len(ids) > 2
                   or any(not isinstance(key, str) or key not in QUESTIONS for key in ids)
                   or len(set(ids)) != len(ids) for ids in history)):
        raise ValueError('Question history must align with context and contain up to two known field IDs per turn')
    return history


# Questions collect descriptions; they do not assert diagnoses or treatment.
# Uncovered topics deliberately have no treatment/reassurance branch.
TOPICS = {
    'neck': (r'\b(?:neck pain|stiff neck|neck ache)|\bneck\b.{0,18}(?:hurt|pain|sore|stiff)|'
             r'\b(?:hurt|injured|pain|sore)\b.{0,15}\bneck\b|'
             r'(?:脖子|颈|頸).{0,6}(?:痛|疼|酸|僵|不舒服)|落枕',
             ('duration', 'trigger', 'impact'), 'neck pain', '颈部不适', '頸部不適'),
    'shoulder': (r'\bshoulders?\b.{0,18}(?:hurt|pain|sore|ache|stiff)|'
                 r'\b(?:pain|sore|ache)\b.{0,15}\bshoulders?\b|肩.{0,6}(?:痛|疼|酸|僵|不舒服)',
                 ('duration', 'trigger', 'impact'), 'shoulder pain', '肩部不适', '肩部不適'),
    'toothache': (r'\btoothache\b|\btooth\b.{0,12}(?:pain|hurt|ache)|牙[痛疼]',
                  ('duration', 'impact'), 'toothache', '牙痛', '牙痛'),
    'mouth_ulcer': (r'\bmouth ulcers?\b|口腔[溃潰][疡瘍]|口[疮瘡]',
                    ('duration', 'impact'), 'mouth ulcer', '口腔溃疡', '口腔潰瘍'),
    'earache': (r'\bearache\b|\bear\b.{0,12}(?:pain|hurt|ache)|耳(?:朵)?[痛疼]',
                ('duration', 'impact'), 'earache', '耳痛', '耳痛'),
    'sleep': (r'\binsomnia\b|\b(?:cannot|can.t) sleep\b|trouble sleeping|difficulty sleeping|失眠|睡不着|睡不著|睡不好',
              ('duration', 'impact'), 'sleep difficulty', '睡眠困难', '睡眠困難'),
    'leg_cramp': (r'\b(?:leg|calf) cramps?\b|(?:腿|脚|腳)抽筋',
                  ('duration', 'impact'), 'leg cramps', '腿抽筋', '腿抽筋'),
    'skin': (r'\b(?:rash|itch|itches|itchy|itching|hives|wound|graze|scraped|insect bite|mosquito bite)\b|皮疹|红疹|紅疹|痒|癢|皮肤|皮膚|虫咬|蟲咬|蚊子咬|伤口|傷口|擦伤|擦傷',
             ('duration', 'location', 'impact'), 'skin concern', '皮肤不适', '皮膚不適'),
    'throat': (r'sore throat|throat.{0,12}(?:hurt|pain|sore)|(?:嗓子|喉咙|喉嚨|咽喉|喉).{0,5}(?:痛|疼)',
               ('duration', 'swallowing', 'fever'), 'sore throat', '喉咙痛', '喉嚨痛'),
    'cough': (r'\bcough(?:ing|ed|s)?\b|咳嗽|咳', ('duration', 'breathing', 'cough_type'), 'cough', '咳嗽', '咳嗽'),
    'voice': (VOICE_REPORT,
              ('duration', 'voice_trigger'), 'hoarse voice', '声音嘶哑', '聲音嘶啞'),
    'knee': (r'\bknees?\b.{0,12}(?:hurt|pain|sore)|膝.{0,5}(?:痛|疼)',
             ('duration', 'mobility', 'trigger', 'swelling'), 'knee pain', '膝痛', '膝痛'),
    'back': (r'\b(?:back pain|backache)|\bback\b.{0,12}(?:hurt|sore)|(?:腰|背).{0,4}(?:痛|疼)',
             ('duration', 'impact', 'trigger'), 'back pain', '腰背痛', '腰背痛'),
    'limb': (r'\b(?:leg|calf|calves|thigh|ankle|foot)\b.{0,18}(?:hurt|pain|sore)|'
              r'\b(?:pain|sore)\b.{0,15}\b(?:leg|calf|ankle)|(?:腿|脚踝|腳踝|足踝|脚|腳).{0,6}(?:痛|疼)|'
              r'\b(?:sprain|sprained|strain|strained)\b|扭伤|扭傷|崴脚|崴腳|拉伤|拉傷',
             ('duration', 'location', 'mobility', 'trigger', 'swelling'), 'leg or ankle pain', '腿脚疼痛', '腿腳疼痛'),
    'headache': (r'\bheadache|\bhead\b.{0,8}(?:hurt|pain)|头痛|頭痛|头疼|頭疼',
                 ('duration', 'location', 'impact'), 'headache', '头痛', '頭痛'),
    'abdominal': (r'\b(?:stomach|tummy|abdominal|belly)\b.{0,12}(?:pain|hurt|ache)|'
                  r'(?:胃|腹|肚子).{0,5}(?:痛|疼)',
                  ('duration', 'location', 'impact'), 'abdominal pain', '腹部不适', '腹部不適'),
    'digestive': (r'\b(?:diarrhoea|diarrhea|vomiting|vomit)\b|腹泻|腹瀉|拉肚子|呕吐|嘔吐',
                  ('duration', 'impact'), 'diarrhoea or vomiting', '腹泻或呕吐', '腹瀉或嘔吐'),
    'menstrual': (r'\b(?:period pain|menstrual pain|period cramps|menstrual cramps)\b|痛经|痛經|经痛|經痛|经期疼痛|經期疼痛',
                  ('duration', 'impact'), 'period pain', '经期疼痛', '經期疼痛'),
    'fever': (r'\b(?:fever|high temperature)\b|发烧|發燒|发热|發熱',
              ('duration', 'temperature'), 'reported fever', '发热', '發熱'),
    'respiratory': (r'\b(?:cold|flu|influenza)\b|感冒|伤风|傷風|流感',
                    ('symptoms', 'duration'), 'respiratory symptoms', '呼吸道不适', '呼吸道不適'),
    'general': (r'\b(?:rash|toothache)|\b(?:tooth|neck)\b.{0,8}(?:hurt|pain)|'
                r'牙痛|牙疼|颈痛|頸痛|脖子痛|皮疹|不舒服|不適|不适|不太舒服|感觉难受|感覺難受',
                ('symptoms', 'duration', 'impact'), 'reported discomfort', '这次不适', '這次不適'),
}

QUESTIONS = {
    'duration': ('How long has this been happening, and when did it start?', '这种不适持续多久了，什么时候开始的？', '這種不適持續多久了，甚麼時候開始的？'),
    'swallowing': ('Can you swallow drinking water now?', '现在能吞咽喝水吗？', '現在能吞嚥喝水嗎？'),
    'fever': ('Have you noticed a fever? If you measured your temperature, what was it? It is fine if you have not measured it.', '有没有发热？如果量过体温，是多少；没量过也可以直接说。', '有沒有發熱？如果量過體溫，是多少；未量過也可以直接說。'),
    'temperature': ('Have you measured your temperature? What was the reading, or has it not been measured?', '量过体温吗，读数是多少？没量过也可以直接说。', '量過體溫嗎，讀數是多少？未量過也可以直接說。'),
    'breathing': ('Is breathing harder than usual now?', '现在呼吸有没有比平时吃力？', '現在呼吸有沒有比平時吃力？'),
    'cough_type': ('Is the cough dry, or are you bringing up phlegm?', '是干咳，还是有痰？', '是乾咳，還是有痰？'),
    'voice_trigger': ('Before the hoarseness, had you been speaking, shouting or singing more than usual?', '声音变哑前，有没有比平时更多地说话、喊叫或唱歌？', '聲音變啞前，有沒有比平時更多地說話、喊叫或唱歌？'),
    'location': ('Where exactly is the discomfort? Please describe the area and which side, if relevant.', '具体不舒服的位置在哪里？可以说明部位，以及左侧、右侧还是两侧。', '具體不舒服的位置在哪裏？可以說明部位，以及左側、右側還是兩側。'),
    'mobility': ('Can you walk and put weight on the painful leg or foot?', '现在能走路并用疼痛的那条腿或脚承重吗？', '現在能走路並用疼痛的那條腿或腳承重嗎？'),
    'trigger': ('Before this started, was there an injury, exercise or another activity?', '开始前有受伤、运动或其他活动吗？', '開始前有受傷、運動或其他活動嗎？'),
    'swelling': ('Have you noticed swelling in the painful area?', '疼痛部位有没有肿胀？', '疼痛部位有沒有腫脹？'),
    'impact': ('How is this affecting normal activities, eating/drinking or sleep?', '目前对日常活动、吃喝或睡眠有什么影响？', '目前對日常活動、飲食或睡眠有甚麼影響？'),
    'symptoms': ('What is the main discomfort you are experiencing? Please describe it in your own words.', '主要是哪种不舒服？可以用自己的话描述。', '主要是哪種不舒服？可以用自己的話描述。'),
}

LABELS = {
    'duration': ('Duration/onset', '持续时间／开始时间', '持續時間／開始時間'),
    'swallowing': ('Swallowing/drinking', '吞咽／喝水', '吞嚥／喝水'),
    'fever': ('Reported fever', '发热情况', '發熱情況'),
    'temperature': ('Temperature reading', '体温读数', '體溫讀數'),
    'breathing': ('Breathing', '呼吸情况', '呼吸情況'),
    'cough_type': ('Cough description', '咳嗽描述', '咳嗽描述'),
    'voice_trigger': ('Voice use', '用嗓情况', '用嗓情況'),
    'location': ('Location', '不适位置', '不適位置'),
    'side': ('Reported side', '侧别', '側別'),
    'mobility': ('Walking/weight bearing', '走路／承重', '走路／承重'),
    'trigger': ('Trigger/activity', '诱因／活动', '誘因／活動'),
    'swelling': ('Swelling', '肿胀情况', '腫脹情況'),
    'impact': ('Effect on activities', '对活动的影响', '對活動的影響'),
    'symptoms': ('Main discomfort', '主要不适', '主要不適'),
}

# Keep body site and side separate, so a short side correction does not erase
# the site or mistake handedness for the side that hurts. Values remain quotes.
SITE = (r'\b(?:calves|calf|thigh|ankle|knee|lower back|upper back|forehead|temple|neck|tooth|abdomen|'
        r'foot|feet|heel|sole|toes?|legs?|elbows?|wrists?|forearms?|arms?|shoulders?)\b|'
        r'小腿|大腿|脚踝|腳踝|足踝|脚背|腳背|足背|脚底|腳底|脚跟|腳跟|脚掌|腳掌|脚趾|腳趾|'
        r'胳膊肘|手肘|肘|手腕|前臂|手臂|肩膀|肩|膝盖|膝蓋|膝|上腹|下腹|左腹|右腹|额头|額頭|太阳穴|太陽穴|后脑|後腦|脖子|颈|頸|牙|腰|腿|脚|腳')
SIDE = r'\b(?:left|right|both)(?:\s+sides?)?\b|(?:左|右)(?:侧|側|边|邊)?|(?:两|兩|双|雙)(?:侧|側|边|邊)?'
ACTIVITY = (r'\b(?:sports?|exercise|running|ran|basketball|football|badminton|tennis|cycling|swimming|hiking|gym)\b|'
            r'运动|運動|跑步|篮球|籃球|羽毛球|网球|網球|乒乓球|踢球|游泳|骑车|騎車|爬山|健身|久坐')

PATTERNS = {
    'duration': r'\b(?:for\s+|since\s+)?(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|a few|several|a|an)\s*(?:hours?|days?|weeks?|months?)\b|'
                r'\b(?:since (?:lunchtime|noon|breakfast|yesterday)|yesterday|today|last night|this morning)\b|今天中午|今日中午|昨天|今天|昨晚|今早|前天|刚刚|剛剛|'
                r'[\d一二两兩三四五六七八九十半几幾]+(?:个|個)?(?:小时|小時|天|日|周|週|星期|个月|個月)',
    'swallowing': r'[^。.!?！？;；,，]*(?:swallow|drink water|吞咽|吞嚥|喝水|饮水|飲水)[^。.!?！？;；,，]*',
    'fever': r'[^。.!?！？;；,，]*(?:fever|temperature|发烧|發燒|发热|發熱|体温|體溫|没量|未量|沒有量|没有量|not measured)[^。.!?！？;；,，]*',
    'temperature': r'(?:\b(?:\d{2}(?:\.\d+)?)\s*(?:°?\s*c\b|degrees|摄氏|攝氏|度)|\b\d{2}\.\d\b|没量|未量|沒量|没有量|沒有量|未測|未测|not measured|haven.t measured)',
    'breathing': r'[^。.!?！？;；,，]*(?:breath|gasp|chok|呼吸|喘|气短|氣短)[^。.!?！？;；,，]*',
    'cough_type': r'[^。.!?！？;；,，]*(?:dry cough|phlegm|mucus|干咳|乾咳|痰)[^。.!?！？;；,，]*',
    'voice_trigger': r'[^。.!?！？;；,，]*(?:shout|sang|singing|speaking|talking|用嗓|喊|唱|说话|說話)[^。.!?！？;；,，]*',
    'location': SITE,
    'mobility': r'[^。.!?！？;；,，]*(?:walk|weight|走路|走不了|不能走|无法走|無法走|承重|负重|負重)[^。.!?！？;；,，]*',
    'trigger': r'[^。.!?！？;；,，]*(?:injur|sprain|strain|twist|fell|fall|trigger|受伤|受傷|扭|崴|拉伤|拉傷|摔|跌|撞|诱因|誘因|' + ACTIVITY + r')[^。.!?！？;；,，]*',
    'swelling': r'[^。.!?！？;；,，]*(?:swell|swollen|肿|腫)[^。.!?！？;；,，]*',
    'impact': r'[^。.!?！？;；,，]*(?:\b(?:activity|activities|sleep|sleeping|eat|eating|work|working|study|studying|bending)\b|走路|睡|吃|上课|上課|活动|活動|弯腰|彎腰|影响|影響|日常|生活|喝水)[^。.!?！？;；,，]*',
}

# Retain latest explicit descriptions, including negations, for safety routing.
SIGNS = {
    'breath': r'(?:cannot|can.t|unable to) breathe|difficulty breathing|short(?:ness)? of breath|breathless|gasping|choking|breathing (?:is )?(?:normal|unchanged)|呼吸困难|呼吸困難|喘不过气|喘不過氣|无法呼吸|無法呼吸|气短|氣短|呼吸正常|呼吸和平时一样|呼吸和平時一樣',
    'chest': r'chest pain|胸痛|胸口痛',
    'swallow': r'(?:cannot|can.t|unable to) swallow|(?:can|able to) swallow|can drink water|无法吞咽|無法吞嚥|不能吞咽|不能吞嚥|吞不下|能吞咽|能吞嚥|能喝水|可以喝水|\bdrooling\b|流口水',
    'swelling': r'\bswelling\b|\bswollen\b|肿胀|腫脹|肿|腫',
    'mobility': r'(?:cannot|can.t|unable to) (?:walk|bear weight|put (?:any )?weight|move my knee)|can walk|can bear weight|不能走|无法走|無法走|走不了|不能承重|无法承重|無法承重|不能负重|不能負重|能走路|可以走路|能承重|可以承重',
    'fever': r'\bfever\b|发烧|發燒|发热|發熱',
    'injury': r'\b(?:injured|injury|sprained|sprain|strained|strain|twisted|fell|fall)\b|受伤|受傷|扭伤|扭傷|崴脚|崴腳|拉伤|拉傷|摔倒|跌倒',
    'numb': r'both legs.{0,18}(?:numb|weak|tingling|pain)|(?:numbness|weakness|tingling|pain).{0,18}both legs|(?:双腿|雙腿).{0,8}(?:麻|无力|無力|痛)|changed shape|deformed|odd angle|numbness|numb|变形|變形|畸形|麻木|发麻|發麻',
    'bladder': r'(?:cannot|can.t|unable to) (?:pee|urinate)|(?:loss of|lost) (?:my )?(?:bladder|bowel) control|bladder incontinence|bowel incontinence|尿不出|无法排尿|無法排尿|大小便失禁|尿失禁',
    'blood': r'cough(?:ing)? up blood|咳血|咳.{0,3}血',
    'side': r'\b(?:left|right|one) (?:leg|calf|thigh)\b|左腿|右腿|左小腿|右小腿|单侧|單側|一条腿|一條腿',
    'severity': r'very painful|severe pain|pain is getting worse|badly swollen|getting worse quickly|剧痛|劇痛|非常痛|越来越痛|越來越痛|严重肿胀|嚴重腫脹',
    'skin': r'\bred\b|\bhot\b|发红|發紅|红肿|紅腫|发烫|發燙',
}


# Safety eligibility is independent of the one topic chosen for follow-up.
# These internal markers are not diagnoses and never become reported facts.
SIGNS.update({'topic_' + name: TOPICS[name][0]
              for name in ('throat', 'voice', 'cough', 'respiratory', 'headache', 'menstrual', 'limb',
                           'toothache', 'mouth_ulcer', 'earache', 'sleep', 'leg_cramp', 'abdominal', 'neck', 'shoulder')})


def safety_report_text(turn, person):
    """Limited scope guard for explicit reports, not general language understanding."""
    text = re.sub(r'"[^"\n]*"|“[^”\n]*”|「[^」\n]*」', ' ', turn)
    clauses = []
    for clause in re.split(r'[。.!?！？;；,，\n]|\bbut\b', text, flags=re.I):
        if match(r'^\s*(?:what\s+)?if\b|\b(?:suppose|hypothetically|example)\b|假如|假设|假設|如果|例如', clause):
            continue
        other = match(r'\b(?:my friend|my roommate|someone else|he|she|his|her)\b|我(?:的)?(?:朋友|室友|同学|同學)|他|她', clause)
        own = match(r"\b(?:i|my)\b|我", clause) and not other
        if (person == 'self' and other) or (person == 'other' and own):
            continue
        clauses.append(clause)
    return '. '.join(clauses)


def topic_of(text):
    text = positive_text(text)
    # Period-associated back/abdominal discomfort must not become ordinary
    # back care. Diarrhoea does not make isolated abdominal pain covered.
    for name in ('menstrual', 'digestive'):
        if match(TOPICS[name][0], text) and not (name == 'digestive' and match(TOPICS['headache'][0], text)):
            return name
    found = [(m.start(), index, name) for index, (name, spec) in enumerate(TOPICS.items())
             if (m := match(spec[0], text))]
    return min(found)[2] if found else None


def educational(text):
    return bool(match(r'\bhow\b.{0,30}(?:set up|adjust).{0,30}(?:laptop|computer|workstation)|'
                      r'\bhow (?:is|are|does|do)\b.{0,80}\b(?:different|differ|compare)\b|'
                      r'\bhow\b.{0,35}\b(?:wash|clean)\b.{0,25}\bhands?\b|'
                      r'\b(?:what is|what are|difference|general|usually|typically|why does|how should i use|how to use)\b|\bcan (?:a|the|colds?|flu)\b|'
                      r'一般|通常|区别|區別|分別|科普|什么是|甚麼是|如何冰敷|怎样冰敷|怎樣冰敷|怎么冰敷|怎麼冰敷|冰敷.{0,5}(?:注意|多久)|'
                      r'(?:一直|应该|應該).{0,10}(?:卧床|臥床|耳语|耳語)|\b(?:ice pack|whisper|bed rest)\b|'
                      r'伸展.{0,12}(?:更痛|加重)|stretch.{0,30}(?:worse|more pain)', text))


def personal_report(text):
    # A real symptom statement remains personal even when its request says
    # "general advice". Questions about hypothetical causes are still education.
    if match(r'\b(?:if|suppose|hypothetically)\b|假如|假设|假設|如果', text):
        return False
    return bool(topic_of(text) and match(r'\b(?:my|i have|i am|i feel|my friend|my roommate)\b|我', text)
                and not match(r'\b(?:what is|what are|why does|why do)\b|什么是|甚麼是|为什么会|為甚麼會', text))


def subject(text):
    return 'other' if match(r'\b(?:my friend|my roommate|someone else)\b|我(?:的)?(?:朋友|室友|同学|同學)', text) else 'self'


def reported_side(turn, site_known):
    candidates = []
    for clause in re.split(r'[。.!?！？;；,，]|\band\b|\bbut\b', turn, flags=re.I):
        # "left-handed" / "右撇子" describe dominance, never symptom side.
        for found in re.finditer(SIDE, clause, re.I):
            before, after = clause[:found.start()], clause[found.end():]
            if match(r'^[-\s]*(?:handed|dominant)\b|^撇子|^利手|^惯用|^慣用', after):
                continue
            adjacent_site = (match(r'^\s*(?:' + SITE + r')', after)
                             or match(r'(?:' + SITE + r')\s*(?:on|at|in)?\s*(?:the)?\s*$', before))
            explicit_side = match(r'\bsides?\b|侧|側|边|邊', found.group())
            bare_reply = match(r'^\s*(?:on\s+)?(?:the\s+)?$', before) and match(r'^\s*$', after)
            if adjacent_site or (site_known and (explicit_side or bare_reply)):
                uncertain = match(r"not sure|don.t know|do not know|不知道|不清楚|不确定|不確定", clause)
                negative = match(r'(?:不是|并非|並非|not)\s*$', before)
                status = 'unknown' if uncertain or negative else 'reported'
                quote = clause.strip() if status == 'unknown' or bare_reply else found.group()
                candidates.append((quote, status, bool(negative)))
    if not candidates:
        return None
    affirmed = [c for c in candidates if not c[2]]
    return (affirmed or candidates)[-1][:2]


# Reply types belong to questions, not individual complaints. They apply to all
# topics that use the same field. Never map an unqualified no to an open field.
BINARY_FIELDS = {'swallowing', 'breathing', 'mobility', 'fever', 'swelling', 'voice_trigger', 'trigger'}
YES = r'yes|yeah|yep|是|是的|对|對'
NO = r'no|nope|不是'
UNKNOWN = r"(?:i )?(?:don.t know|do not know|not sure)|不知道|不清楚|不确定|不確定|说不准|說不準"


def short_reply(field, text):
    if match(r'^(?:' + UNKNOWN + r')[。.!！\s]*$', text):
        return 'unknown', None
    if field in {'temperature', 'fever'} and match(r"^(?:没测|沒測|未测|未測|没量|沒量|未量|not measured|haven.t measured)[。.!！\s]*$", text):
        return 'unknown', None
    if field in BINARY_FIELDS:
        ability = field in {'swallowing', 'mobility'}
        yes = YES + (r'|can|i can|able to|可以|能|能的|可以的' if ability else r'|有|有的')
        no = NO + (r'|cannot|can.t|i cannot|i can.t|不能|不可以|不行' if ability else r'|没有|沒有|没|沒|无|無')
        if match(r'^(?:' + yes + r')[。.!！\s]*$', text): return 'reported', True
        if match(r'^(?:' + no + r')[。.!！\s]*$', text): return 'reported', False
        if field == 'breathing' and match(r'^(?:normal|unchanged|正常|和平时一样|和平時一樣)[。.!！\s]*$', text):
            return 'reported', False
    if field == 'cough_type' and match(r'^(?:dry|wet|干的|乾的|干咳|乾咳|有痰|没痰|沒痰)[。.!！\s]*$', text):
        return 'reported', None
    return None


def bind_short_replies(episode, turn, pending, index):
    """Bind ordered answers or one uniquely compatible answer; otherwise abstain."""
    pieces = [p.strip() for p in re.split(r'[,，;；。!！?？]|(?<!\d)\.(?!\d)', turn) if p.strip()]
    remaining = [key for key in pending if episode.facts.get(key, {}).get('turn') != index]
    pairs = []
    if len(pieces) == len(pending) and len(pieces) > 1:
        # Two terse answers follow the two displayed questions in order. A
        # descriptive answer already parsed for its field is retained as-is.
        valid = all(episode.facts.get(key, {}).get('turn') == index or short_reply(key, piece)
                    for key, piece in zip(pending, pieces))
        if valid: pairs = [(key, piece) for key, piece in zip(pending, pieces) if key in remaining]
    elif len(pieces) == 1:
        compatible = [(key, pieces[0]) for key in remaining if short_reply(key, pieces[0])]
        if len(compatible) == 1: pairs = compatible
    for key, quote in pairs:
        status, value = short_reply(key, quote)
        episode.facts[key] = {'text': quote[:600], 'status': status, 'turn': index,
                              'response_to': key, 'answered_question': QUESTIONS[key][0]}
        # These canonical routing signs express only the answered predicate.
        # Normal breathing never implies no chest pain; exercise never implies
        # an injury. Raw user text is retained separately in the fact.
        if status == 'reported' and value is not None:
            sign = {'breathing': ('breath', 'difficulty breathing', value),
                    'swallowing': ('swallow', 'cannot swallow', not value),
                    'mobility': ('mobility', 'cannot bear weight', not value),
                    'fever': ('fever', 'fever', value), 'swelling': ('swelling', 'swelling', value)}.get(key)
            if sign:
                episode.signs[sign[0]] = {'text': sign[1], 'positive': sign[2], 'turn': index}


@dataclass
class Episode:
    topic: str
    turns: list
    facts: dict = field(default_factory=dict)
    signs: dict = field(default_factory=dict)
    questions: list = field(default_factory=list)
    continuation: bool = False
    limited: bool = False
    declined: bool = False
    closed: bool = False
    asked: dict = field(default_factory=dict)
    question_history: list = field(default_factory=list)
    review_info: dict = field(default_factory=dict)
    dialogue_proposal: dict = field(default_factory=dict)
    dialogue_info: dict = field(default_factory=dict)

    def label(self, language):
        return TOPICS[self.topic][{'en': 2, 'zh-Hans': 3, 'zh-Hant': 4}[language]]

    def safety_text(self):
        # Latest descriptions replace earlier same-sign descriptions. Do not
        # concatenate the complete raw history and revive corrected warnings.
        details = [v['text'] for v in self.signs.values() if v['positive']]
        if 'location' in self.facts:
            details.append(self.facts['location']['text'])
        label = 'limb pain' if self.topic == 'limb' else TOPICS[self.topic][2]
        return 'I have ' + label + '. ' + '. '.join(details)

    def model_question(self, current):
        facts = '\n'.join(f"{key} (user turn {value['turn'] + 1}): {value['status']}: {value['text']}"
                          + (f" [answer to: {value['answered_question']}]" if 'answered_question' in value else '')
                          for key, value in self.facts.items())
        return (f"Original request: {self.turns[0]}\nCurrent clarification: {current}\n"
                f"Current complaint: {TOPICS[self.topic][2]}\nLatest user-reported details (later corrections replace earlier details):\n{facts}\n"
                'Address the latest specific user question using the current complaint and corrected details. '
                'If the latest turn only supplies a short answer or correction, continue helping with the original request. '
                'For a fact correction, briefly acknowledge the corrected report and give only the most relevant '
                'source-backed guidance, normally one short paragraph. Do not restart a broad causes/care catalogue. '
                'No earlier assistant answers are supplied, so do not claim that advice was already given. '
                'Do not repeat an earlier explanation when the user asks a different follow-up question. '
                'Unmentioned, unknown or declined fields are not normal/negative findings. '
                'Unresolved replies are also unknown; do not interpret them as confirmed findings. '
                'These are user reports, not verified medical findings. Do not diagnose or assume it is safe to wait.')

    def retrieval_question(self):
        # Retrieval sees the complaint and user descriptions, not protocol
        # instructions or English labels for questions asked by the app.
        # A personal symptom report needs relevant practical/care information,
        # rather than a catalogue of other conditions' symptom lists.
        descriptions = [v['text'] for key, v in self.facts.items()
                        if v['status'] == 'reported' and not v.get('response_to')]
        label = 'limb pain' if self.topic == 'limb' else TOPICS[self.topic][2]
        return (label + ' ' + self.turns[0] + ' ' + ' '.join(descriptions)
                + ' self care treat yourself GP appointment advice')

    def metadata(self, language):
        i = {'en': 0, 'zh-Hans': 1, 'zh-Hant': 2}[language]
        questions = [{'id': key, 'text': QUESTIONS[key][i]} for key in self.questions]
        for q in questions:
            if q['id'] == 'duration':
                q['text'] = (f'How long have you had this {self.label(language)}, and when did it start?' if language == 'en'
                             else f'这次{self.label(language)}持续多久了，什么时候开始的？' if language == 'zh-Hans'
                             else f'這次{self.label(language)}持續多久了，甚麼時候開始的？')
            elif q['id'] == 'location' and 'side' in self.facts:
                q['text'] = ('Which specific area hurts? I have recorded the side; you do not need to repeat it.' if language == 'en'
                             else '具体是哪个部位不舒服？侧别已记录，不用重复。' if language == 'zh-Hans'
                             else '具體是哪個部位不舒服？側別已記錄，不用重複。')
            if self.asked.get(q['id'], 0) > 1:
                q['text'] = ({'en': 'I still need to confirm this detail; it is fine to say you are unsure: ',
                              'zh-Hans': '这一项还没确认，不清楚也可以直接说：',
                              'zh-Hant': '這一項仍未確認，不清楚也可以直接說：'}[language] + q['text'])
        return {'topic': self.topic, 'topic_label': self.label(language),
                'questions': questions,
                'reported': [{'id': key, 'label': LABELS[key][i], **value} for key, value in self.facts.items()],
                'turns': self.turns, 'active': len(self.turns) <= MAX_CONTEXT_TURNS
                and sum(map(len, self.turns)) <= MAX_CONTEXT_CHARS and not self.declined and not self.closed,
                'collection_state': [{'id': key, 'status': self.facts.get(key, {}).get('status', 'missing'),
                                      'asked': self.asked.get(key, 0)} for key in TOPICS[self.topic][1]],
                'question_history': [*self.question_history, list(self.questions)],
                'continuation': self.continuation, 'limited': self.limited,
                'complete': not self.questions, 'declined': self.declined, 'closed': self.closed,
                'intake_review': self.review_info,
                'dialogue_policy': self.dialogue_info,
                'reviewed_facts': [{'field': key, 'text': value['text'], 'turn': value['turn'], 'status': value['status']}
                                   for key, value in self.facts.items() if value.get('origin') == 'semantic_review']}

    def message(self, language):
        if self.dialogue_info:
            # The model selects the needed fields; reviewed phrasing preserves
            # the field semantics used to bind the user's next short answer.
            return ' '.join(q['text'] for q in self.metadata(language)['questions'])
        prefix = {'en': 'A little more detail would help. ', 'zh-Hans': '我想先了解一下具体情况。', 'zh-Hant': '我想先了解一下具體情況。'}[language]
        if self.continuation:
            prefix = {'en': 'Thanks. Just the remaining details: ', 'zh-Hans': '收到，再补充还没确认的情况：', 'zh-Hant': '收到，再補充仍未確認的情況：'}[language]
            if acknowledgement := self.acknowledgement(language):
                prefix = acknowledgement + ' '
        return prefix + ' '.join(q['text'] for q in self.metadata(language)['questions'])

    def acknowledgement(self, language):
        i = {'en': 0, 'zh-Hans': 1, 'zh-Hant': 2}[language]
        parts = [f"{LABELS[key][i]}: {value['text']}" for key, value in self.facts.items()
                 if value['turn'] == len(self.turns) - 1 and value.get('response_to')
                 and value['status'] in {'reported', 'unknown'}]
        if not parts:
            return ''
        return {'en': 'Recorded your replies — ', 'zh-Hans': '已记录你的回答：', 'zh-Hant': '已記錄你的回答：'}[language] + '; '.join(parts) + ('。' if i else '.')


def prepare(question, context=None, context_questions=None):
    previous = validate_context(context)
    question_history = validate_question_history(context_questions, len(previous))
    current_topic = topic_of(question)
    closing = bool(previous and match(r'^(?:thanks|thank you|谢谢|謝謝|不用了|不用問了|不用问了|'
                                     r'(?:我(?:的)?[^,，。;；]{0,8})?(?:已经|已經|现在|現在)?(?:不痛了|不咳了|好了|没事了|沒事了)|'
                                     r'my (?:throat|leg|back|knee|head)(?: pain)? (?:no longer hurts|is fine now)|the pain is gone)[。.!！\s]*$', question))
    # Clear topic/person changes and ordinary education questions before replay.
    skip_request = match(r'skip (?:the )?questions|just general|不要再问|不要再問|别问|別問|先给一般|先給一般', question)
    reference_back = previous and match(r'^(?:那|这样|這樣|这种|這種|那么|那麼|so\b|then\b|what about\b)|\b(?:this pain|this symptom)\b', question)
    general_personal = (personal_report(question) and not educational(
        re.sub(r'\b(?:general|usually|typically)\b|一般|通常', '', question, flags=re.I)))
    if concepts(question) & {'hand_hygiene', 'mask', 'antibiotic'} or (educational(question) and not general_personal and not (previous and (skip_request or reference_back))) or match(r'新问题|新問題|换个问题|換個問題|另一个问题|另一個問題|new topic|different question|unrelated', question):
        return None
    if previous:
        old_topic = topic_of(previous[0])
        respiratory = {'throat', 'cough', 'voice', 'fever', 'respiratory'}
        same_family = (old_topic in respiratory and current_topic in respiratory
                       and not (personal_report(question) and current_topic != old_topic))
        if old_topic in respiratory and current_topic in respiratory and not same_family:
            # A new respiratory complaint is not a retraction of an unresolved
            # breathing/swallowing warning. Care boundaries retain that episode.
            old_episode = prepare(previous[-1], previous[:-1],
                                  question_history[:-1] if question_history is not None else None)
            same_family = bool(respiratory_safety(old_episode))
        explicit_subject = match(r'\b(?:i|my)\b|我', question)
        continuation_cue = match(r"^(?:不知道|不清楚|不确定|不確定|补充|補充|更正|纠正|糾正|不是|not sure|i don.t know|actually|correction)", question)
        if (subject(question) != subject(previous[0]) and explicit_subject) or (
                current_topic and current_topic != old_topic and not same_family
                and not continuation_cue and not match(r'\balso\b|\bas well\b|还|還|也', question)):
            previous = []
            question_history = [] if question_history is not None else None
    topic = topic_of(previous[0]) if previous else current_topic
    if topic == 'respiratory' and current_topic in {'throat', 'cough', 'voice', 'fever'}:
        topic = current_topic
    if not topic:
        return None
    # Health-information requests that are not symptom reports do not need an intake.
    if not previous and match(r'\b(?:what causes|why do|what warning signs|what are the symptoms)\b|'
                               r'症状有哪些|症狀有哪些|有什[么麼]症[状狀]|为什么会|為甚麼會', question) and not match(r'\b(?:my|i have|i am)\b|我', question):
        return None
    turns = previous + [question]
    episode = Episode(topic, turns, continuation=bool(previous), closed=closing)
    required = TOPICS[topic][1]
    pending = []
    rounds = 0
    for index, turn in enumerate(turns):
        unknown = bool(match(r"don't know|do not know|not sure|不知道|不太清楚|不清楚|不确定|不確定|说不准|說不準", turn))
        decline = bool(match(r'do not want to|don.t want to|prefer not|不想回答|不想说|不想說|不方便说|不方便說', turn))
        skip = bool(match(r'skip (?:the )?questions|just general|不要再问|不要再問|别问|別問|先给一般|先給一般', turn))
        episode.declined |= decline or skip
        for key, pattern in PATTERNS.items():
            matches = list(re.finditer(pattern, turn, re.I))
            if key == 'duration':
                # Do not replace sore-throat onset with the onset of an added
                # cough (or vice versa). Later corrections within a clause win.
                candidates = []
                rejected_duration = False
                for clause in re.split(r'[。!?！？;；,，]|(?<!\d)\.(?!\d)|\band\b|\bbut\b', turn, flags=re.I):
                    named = topic_of(clause)
                    if match(ACTIVITY, clause) and named is None:
                        # "Played badminton for weeks" is activity history,
                        # not evidence that pain has lasted that long.
                        continue
                    if named in {None, topic} or topic == 'respiratory':
                        for candidate in re.finditer(pattern, clause, re.I):
                            prefix = clause[:candidate.start()]
                            if match(r'(?:不是|并非|並非|不是持续|不是持續|\bnot(?:\s+for|\s+since)?)\s*$', prefix):
                                rejected_duration = True
                                continue
                            candidates.append(candidate)
                matches = candidates
                if rejected_duration and not matches:
                    # A rejected old value without a replacement is unresolved,
                    # never an affirmative onset and never the stale old value.
                    episode.facts[key] = {'text': turn[:600], 'status': 'unresolved', 'turn': index}
            if key == 'temperature':
                matches = list(re.finditer(r'\d{2,3}(?:\.\d+)?\s*(?:°?\s*[cf]\b|℃|degrees|摄氏|攝氏|度)|没量|未量|沒量|没有量|沒有量|not measured|haven.t measured', turn, re.I))
                if not matches and (topic == 'fever' or set(pending) & {'fever', 'temperature'} or match(r'temp|体温|體溫', turn)):
                    matches = list(re.finditer(r'\d{2}\.\d+', turn))
            if matches:
                raw = matches[-1].group().strip()[:600]
                uncertain_fever = match(r"(?:不知道|不清楚|not sure|don.t know).{0,15}(?:是否|有没有|有沒有|if|whether).{0,10}(?:发烧|發燒|发热|發熱|fever)|"
                                        r'(?:不知道|不清楚).{0,8}(?:体温|體溫)|(?:fever|发烧|發燒).{0,8}(?:不清楚|not sure|unknown)', raw)
                status = 'unknown' if key in {'temperature', 'fever'} and (uncertain_fever or match(r'没量|沒量|未量|未测|未測|not measured|haven.t measured', raw)) else 'reported'
                episode.facts[key] = {'text': raw, 'status': status, 'turn': index}
        side = reported_side(turn, 'location' in episode.facts or 'location' in pending)
        person = subject(re.split(r'[。.!?！？;；,，]', turns[0])[0])
        sign_text = safety_report_text(turn, person)
        episode.signs.update(reported_signs(sign_text, index))
        if side:
            episode.facts['side'] = {'text': side[0], 'status': side[1], 'turn': index}
        if match(r"(?:不知道|不清楚|不太清楚|记不清|記不清).{0,10}(?:多久|开始|開始|何时|何時)|"
                 r'(?:多久|何时|何時).{0,10}(?:不知道|不清楚|记不清|記不清)|'
                 r"(?:don.t know|not sure).{0,15}(?:how long|when)", turn):
            episode.facts['duration'] = {'text': turn[:600], 'status': 'unknown', 'turn': index}
        for key, pattern in SIGNS.items():
            matches = list(re.finditer(pattern, sign_text, re.I))
            if matches:
                found = matches[-1]
                prefix = sign_text[max(0, found.start() - 35):found.start()]
                negated = match(r"(?:\b(?:no|not|without|never|don't have|do not have)\s*(?:any\s*)?|(?:没有|沒有|没|沒|无|無|并无|並無|不是)(?:明显|明顯)?)$", prefix)
                negated = negated or not match(re.escape(found.group()), positive_text(sign_text))
                uncertain = match(r"(?:not sure if|don.t know if|不知道|不清楚|有没|有沒|是否)[^,，。;；]{0,20}$", prefix)
                uncertain = uncertain or (key == 'injury' and match(r'could it be|is it|是不是|会不会|會不會|是否', turn))
                episode.signs[key] = {'text': found.group(), 'turn': index, 'positive': not bool(negated or uncertain)}
        if side:
            # A later side correction, uncertainty or bilateral report must not
            # leave the old unilateral sign active in selected warning checks.
            episode.signs.pop('side', None)
            site = episode.facts.get('location', {}).get('text', '')
            if side[1] == 'reported' and match(r'^(?:calf|calves|thigh|leg|legs|小腿|大腿|腿)$', site):
                if match(r'left|左', side[0]):
                    episode.signs['side'] = {'text': 'left leg', 'turn': index, 'positive': True}
                elif match(r'right|右', side[0]):
                    episode.signs['side'] = {'text': 'right leg', 'turn': index, 'positive': True}
        effort = match(r'harder than usual|more difficult than usual|比平时吃力|比平時吃力|有点吃力|有點吃力', turn)
        if 'breathing' in pending and effort:
            before = turn[:effort.start()]
            negative = match(r'(?:not|no|没有|沒有|没|沒|不)(?:觉得|覺得|感到)?\s*$', before)
            uncertain = match(r'not sure|don.t know|不知道|不清楚|是否|会不会|會不會', before)
            episode.facts['breathing'] = {'text': turn[:600], 'status': 'reported', 'turn': index}
            if uncertain:
                episode.facts['breathing']['status'] = 'unknown'
            episode.signs['breath'] = {'text': 'difficulty breathing', 'turn': index, 'positive': not bool(negative or uncertain)}
        if pending == ['breathing'] and match(r'^(?:no|unchanged|normal|没有|沒有|正常|和平时一样|和平時一樣)[。.!！\s]*$', turn):
            episode.facts['breathing'] = {'text': turn, 'status': 'reported', 'turn': index}
            episode.signs['breath'] = {'text': 'difficulty breathing', 'turn': index, 'positive': False}
        if set(pending) & {'fever', 'temperature'} and episode.facts.get('temperature', {}).get('turn') == index:
            episode.facts['fever'] = dict(episode.facts['temperature'])
        bind_short_replies(episode, turn, pending, index)
        if topic not in {'respiratory', 'general'}:
            symptom = match(TOPICS[topic][0], turn)
            if symptom:
                episode.facts['symptoms'] = {'text': symptom.group(), 'status': 'reported', 'turn': index}
        elif topic_of(turn) not in {None, 'respiratory', 'general'} or match(r'鼻塞|流鼻|鼻涕|sneez|runny nose|blocked nose|tooth|neck|rash|牙|颈|頸|脖子|皮疹', turn):
            episode.facts['symptoms'] = {'text': turn[:600], 'status': 'reported', 'turn': index}
        bare_unknown = bool(match(r"^(?:i )?(?:don't know|do not know|not sure|不知道|不太清楚|不清楚|不确定|不確定|说不准|說不準)[。.!！\s]*$", turn))
        if bare_unknown or decline:
            for key in pending:
                if key not in episode.facts or episode.facts[key]['turn'] != index:
                    episode.facts[key] = {'text': turn[:600], 'status': 'declined' if decline else 'unknown', 'turn': index}
        if 'fever' in episode.facts and episode.facts['fever']['status'] == 'unknown':
            episode.facts['temperature'] = dict(episode.facts['fever'])
        # Central per-field retry budget, shared by every symptom family. A
        # second unanswered/unparseable prompt is retained as unresolved rather
        # than queued again or converted to a normal finding.
        for key in pending:
            if key not in episode.facts and episode.asked.get(key, 0) >= 2:
                episode.facts[key] = {'text': turn[:600], 'status': 'unresolved', 'turn': index,
                                      'response_to': key, 'answered_question': QUESTIONS[key][0]}
        missing = [key for key in required if key not in episode.facts]
        made_progress = any(episode.facts.get(key, {}).get('turn') == index for key in [*required, 'side'])
        pending = (question_history[index] if index < len(turns) - 1 and question_history is not None
                   else missing[:1 if index > 0 and not made_progress else 2])
        for key in pending:
            episode.asked[key] = episode.asked.get(key, 0) + 1
        if index < len(turns) - 1 and pending:
            rounds += 1
        if index < len(turns) - 1:
            episode.question_history.append(list(pending))
    episode.limited = (rounds >= MAX_QUESTION_ROUNDS or len(turns) > MAX_CONTEXT_TURNS
                       or sum(map(len, turns)) > MAX_CONTEXT_CHARS)
    episode.questions = [] if episode.limited or episode.declined or episode.closed else pending
    if not episode.questions:
        for key in pending:
            episode.asked[key] -= 1
    return episode


def respiratory_safety(episode):
    """Selected current reported signs, supported by existing safety-only passages."""
    if not episode:
        return None
    text = positive_text(episode.safety_text())
    topics = {key[6:] for key, value in episode.signs.items()
              if key.startswith('topic_') and value['positive']}
    breathing = match(r'difficulty breathing|short of breath|breathless|cannot breathe|can.t breathe|gasping|choking|呼吸困难|呼吸困難|喘不过气|喘不過氣|无法呼吸|無法呼吸|气短|氣短', text)
    if topics & {'throat', 'voice', 'cough', 'respiratory'} and match(
            r'(?:cannot|can.t|unable to) swallow|无法吞咽|無法吞嚥|不能吞咽|不能吞嚥|吞不下|流口水|\bdrooling\b', text):
        return {'route': 'urgent', 'source_ids': ['nhs-throat-en:emergency']}
    if topics & {'throat', 'voice'} and breathing:
        return {'route': 'urgent', 'source_ids': ['nhs-throat-en:emergency' if 'throat' in topics else 'nhs-laryngitis-en:emergency']}
    if topics & {'cough', 'respiratory'} and (breathing or match(r'chest pain|胸痛|胸口痛|cough.{0,12}blood|咳血|咳.{0,3}血', text)):
        return {'route': 'seek_care', 'source_ids': ['nhs-cough-en:urgent']}
    return None
