"""Small, inspectable BM25 baseline with bilingual vocabulary expansion.

This is lexical retrieval, not multilingual embeddings or a confidence estimator.
"""
from collections import Counter
import json
import math
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
STOP = set('a an the is are was were am be been being i me my you your we our it its '
           'what which how do does did can could should would will to of for from and '
           'or in on at with about have has had as by this that these those please '
           'tell explain general information certain one some any not than more'.split())

# Retrieval vocabulary only: these mappings do not assert a diagnosis.
VOICE_REPORT = (r'\b(?:hoarse|hoarseness|raspy|croaky|lost (?:my |your |his |her )?voice|voice loss)\b|'
                r'(?:嗓子|嗓音|喉咙|喉嚨|声音|聲音).{0,5}(?:哑|啞)|声嘶|聲嘶|失声|失聲')
CONCEPTS = {
    'fever': ['fever', 'high temperature', '发烧', '發燒', '发热', '發熱'],
    'toothache': ['toothache', 'tooth pain', 'tooth hurts', 'my tooth', '牙痛', '牙疼'],
    'mouth_ulcer': ['mouth ulcer', 'mouth ulcers', '口腔溃疡', '口腔潰瘍', '口腔溃疡', '口疮', '口瘡'],
    'earache': ['earache', 'ear pain', 'ear hurts', 'my ear', '耳痛', '耳朵痛', '耳朵疼'],
    'sleep': ['insomnia', 'cannot sleep', "can't sleep", 'trouble sleeping', 'difficulty sleeping', '失眠', '睡不着', '睡不著', '睡不好'],
    'leg_cramp': ['leg cramp', 'leg cramps', 'calf cramp', 'calf cramps', '腿抽筋', '小腿抽筋', '脚抽筋', '腳抽筋'],
    'abdominal_pain': ['stomach ache', 'stomach pain', 'abdominal pain', 'belly pain', 'my stomach', '肚子痛', '肚子疼', '腹痛', '胃痛', '胃疼'],
    'skin': ['skin', 'rash', 'itch', 'itching', 'itchy', '皮肤', '皮膚', '皮疹', '红疹', '紅疹', '瘙痒', '搔癢', '痒', '癢'],
    'wound': ['cut', 'cuts', 'graze', 'grazes', 'scrape', 'scraped', 'wound', '伤口', '傷口', '擦伤', '擦傷', '割伤', '割傷'],
    'insect_bite': ['insect bite', 'insect bites', 'insect sting', 'mosquito bite', 'mosquito bites', 'bee sting', '虫咬', '蟲咬', '蚊子咬', '蚊虫叮咬', '蚊蟲叮咬', '被蚊子', '蜂蜇'],
    'hives': ['hives', 'urticaria', '荨麻疹', '蕁麻疹'],
    'digestive': ['diarrhoea', 'diarrhea', 'vomit', 'vomiting', 'being sick', '腹泻', '腹瀉', '拉肚子', '呕吐', '嘔吐'],
    'dehydration': ['dehydration', 'dehydrated', 'oral rehydration', '脱水', '脫水', '补液盐', '補液鹽'],
    'headache': ['headache', 'headaches', 'head pain', '头痛', '頭痛', '头疼', '頭疼'],
    'tension_headache': ['tension headache', 'tension headaches', '紧张型头痛', '緊張型頭痛'],
    'menstrual': ['period pain', 'period cramps', 'menstrual pain', 'menstrual cramps', '痛经', '痛經', '经痛', '經痛', '经期疼痛', '經期疼痛'],
    'heavy_period': ['heavy periods', 'heavy period', 'heavy menstrual bleeding', '经量过多', '經量過多', '月经过多', '月經過多'],
    'cold': ['common cold', 'colds', 'cold', '感冒', '伤风', '傷風', '鼻塞', '流鼻水', '流鼻涕'],
    'influenza': ['influenza', 'flu', '流感', '流行性感冒'],
    'antibiotic': ['antibiotic', 'antibiotics', 'amoxicillin', '抗生素', '阿莫西林'],
    'hand_hygiene': ['hand hygiene', 'handwashing', 'hand washing', 'wash hands', 'wash my hands',
                     'clean hands', 'clean my hands', 'handrub', 'sanitizer', 'soap',
                     '洁手', '潔手', '洗手', '清洁双手', '清潔雙手', '搓手液', '梘液', '肥皂'],
    'mask': ['mask', 'masks', '口罩'],
    'voice': ['voice', 'hoarse', 'hoarseness', 'whisper', 'whispering', 'laryngitis',
              '声音', '聲音', '嗓音', '嘶哑', '嘶啞', '耳语', '耳語', '喉炎'],
    'throat': ['throat', '嗓子', '嗓子痛', '喉咙', '喉嚨', '喉痛', '咽喉', '喉咙痛', '喉嚨痛'],
    'cough': ['cough', 'coughs', 'coughing', '咳嗽', '咳'],
    'breathing': ['breath', 'breathing', 'gasping', 'choking', '呼吸', '喘不过气', '喘不過氣'],
    'sprain': ['sprain', 'sprains', 'sprained', 'strain', 'strains', 'strained', 'pulled muscle',
               'twisted my ankle', 'rolled my ankle', '扭伤', '扭傷', '崴脚', '崴腳', '拉伤', '拉傷'],
    'knee': ['knee', 'knees', '膝', '膝盖', '膝蓋'],
    'back': ['back pain', 'backache', 'my back', 'lower back', '背痛', '背疼', '腰痛', '腰疼', '腰背', '后背', '後背'],
    'leg': ['leg', 'legs', 'calf', 'calves', 'thigh', 'thighs', '腿'],
    'ankle': ['ankle', 'ankles', '脚踝', '腳踝', '足踝'],
    'neck': ['neck pain', 'my neck', 'stiff neck', 'neck ache', 'neck strain', 'neck stiffness', '颈', '頸', '脖子', '落枕'],
    'shoulder': ['shoulder', 'shoulders', '肩膀', '肩膊', '肩痛', '肩疼', '肩酸', '肩颈', '肩頸'],
}
EXPANSIONS = {
    'fever': 'adult high temperature fever',
    'toothache': 'toothache tooth dentist',
    'mouth_ulcer': 'mouth ulcers',
    'earache': 'earache ear pain',
    'sleep': 'insomnia sleeping habits',
    'leg_cramp': 'leg cramps',
    'abdominal_pain': 'stomach ache abdominal pain',
    'skin': 'skin itching rash',
    'wound': 'cut graze wound cleaning dressing',
    'insect_bite': 'insect bite sting',
    'hives': 'hives rash',
    'digestive': 'diarrhoea vomiting fluids',
    'dehydration': 'dehydration fluids rehydration',
    'headache': 'headache headaches',
    'tension_headache': 'tension headaches',
    'menstrual': 'period pain',
    'heavy_period': 'heavy periods',
    'cold': 'cold colds nose runny blocked sneezing',
    'influenza': 'flu influenza',
    'antibiotic': 'antibiotics antibiotic bacterial viruses',
    'hand_hygiene': 'hand hygiene hands washing soap handrub',
    'mask': 'mask surgical masks',
    'voice': 'voice hoarse laryngitis',
    'throat': 'throat sore',
    'cough': 'cough coughing',
    'breathing': 'breathing breath difficulty',
    'sprain': 'sprains strains sprain strain injury',
    'knee': 'knee pain swelling',
    'back': 'back pain',
    'leg': 'leg pain',
    'ankle': 'ankle pain',
    'neck': 'neck pain',
    'shoulder': 'shoulder pain',
}
MSK_TOPICS = {'knee': {'knee_pain'}, 'back': {'back_pain'},
              'sprain': {'sprain_strain'}, 'leg': {'sports_activity'}, 'ankle': {'ankle_pain'},
              'neck': {'neck_pain', 'neck_shoulder_ergonomics'},
              'shoulder': {'shoulder_pain', 'neck_shoulder_ergonomics'}}
TOPIC_FILTERS = {**MSK_TOPICS, 'skin': {'skin'}, 'wound': {'wound'},
                 'toothache': {'toothache'}, 'mouth_ulcer': {'mouth_ulcer'}, 'earache': {'earache'},
                 'sleep': {'sleep'}, 'leg_cramp': {'leg_cramp'}, 'abdominal_pain': {'abdominal_pain'},
                 'fever': {'fever'},
                 'insect_bite': {'insect_bite'}, 'hives': {'hives'}, 'digestive': {'digestive', 'dehydration'},
                 'dehydration': {'dehydration'}, 'headache': {'headache'},
                 'tension_headache': {'tension_headache', 'headache'},
                 'menstrual': {'menstrual'}, 'heavy_period': {'heavy_periods'}}
DETAILS = [
    (['日记', '日記', 'diary'], 'headache diary'),
    (['衣物', '衣服', '床单', '床單', '传播', '傳播', 'laundry'], 'spreading infection wash clothing bedding detergent'),
    (['果汁', '汽水', 'fruit juice', 'fizzy'], 'fruit juice fizzy drinks'),
    (['补水', '補水', '喝水', '饮水', '飲水'], 'drink fluids small sips water'),
    (['温和运动', '溫和運動', 'gentle exercise'], 'gentle exercise swimming walking cycling yoga'),
    (['放松', '放鬆', 'relaxation'], 'relax exercise yoga massage'),
    (['睡眠', 'sleep habits'], 'sleep sleeping problems'),
    (['卧床', '臥床', 'bed rest', 'stay in bed', 'rest in bed'], 'do not stay in bed for long periods of time'),
    (['冰敷', 'ice pack', 'cold pack'], 'ice pack wrapped tea towel minutes'),
    (['热敷', '熱敷', 'heat pack'], 'heat pack hot water bottle wrapped'),
    (['活动', '活動', 'stay active'], 'stay active daily activities'),
    (['伸展', '拉伸', 'stretch', 'stretches'], 'exercises stretches stop worse pain gp advice'),
    (['区别', '區別', '分别', '分別', '差异', '差異', 'difference', 'versus', ' vs '], 'difference comparison'),
    (['耳语', '耳語', 'whispering'], 'whisper'),
    (['污垢', '脏', '髒', 'dirty', 'soiled'], 'visibly dirty soiled soap water'),
    (['多久', '几秒', '幾秒', 'seconds'], 'seconds rub'),
    (['摘下', '卸除', '取下', 'remove'], 'remove removing taking off straps ear loops'),
    (['佩戴', '戴上', 'put on'], 'wearing fit nose mouth chin'),
    (['痰', 'mucus'], 'mucus'),
    (['看校医', '看校醫', '看医生', '看醫生', '就医', '就醫', '求医', '求醫', 'see a doctor', 'see a gp'], 'gp appointment advice'),
]


def normalized(text):
    return unicodedata.normalize('NFKC', text).lower()


def contains(text, alias):
    if re.search(r'[\u3400-\u9fff]', alias):
        return alias in text
    return re.search(r'(?<![a-z])' + re.escape(alias) + r'(?![a-z])', text) is not None


def concepts(text):
    text = normalized(text)
    found = {key for key, aliases in CONCEPTS.items() if any(contains(text, a) for a in aliases)}
    if re.search(VOICE_REPORT, text, re.I):
        found.add('voice')
    return found


def tokens(text):
    text = normalized(text)
    words = [w for w in re.findall(r'[a-z]+', text) if w not in STOP]
    for run in re.findall(r'[\u3400-\u9fff]+', text):
        words.extend(run[i:i + 2] for i in range(len(run) - 1))
    words.extend('concept_' + key for key in concepts(text))
    return words


def expanded_query(query):
    text = normalized(query)
    extra = ' '.join(EXPANSIONS[c] for c in sorted(concepts(query)))
    extra += ' ' + ' '.join(value for aliases, value in DETAILS if any(a in text for a in aliases))
    return query + ' ' + extra


class Retriever:
    def __init__(self, path=None):
        path = path or ROOT / 'knowledge/chunks.jsonl'
        self.all_chunks = [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
        self.chunks = [c for c in self.all_chunks if c['use'] == 'general_retrieval']
        self.counts = [Counter(tokens(c['title'] + ' ' + c['locator'] + ' ' + c['text'])) for c in self.chunks]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.average = sum(self.lengths) / max(1, len(self.lengths))
        self.df = Counter(term for count in self.counts for term in count)

    def search(self, query, top_k=3, source_language=None):
        if source_language not in {None, 'en', 'zh-Hant'}:
            raise ValueError('Unsupported source language')
        # A supported topic is required; generic words such as "doctor" do not
        # establish evidence coverage. Even a topic match does not prove entailment.
        if not concepts(query):
            return []
        query_concepts = concepts(query)
        focus = next((c for c in ['wound', 'insect_bite', 'hives', 'skin', 'heavy_period', 'menstrual', 'tension_headache', 'headache',
                                  'toothache', 'mouth_ulcer', 'earache', 'sleep', 'leg_cramp',
                                  'dehydration', 'digestive', 'abdominal_pain', 'neck', 'shoulder', 'knee', 'back', 'sprain', 'ankle', 'leg',
                                  'antibiotic', 'hand_hygiene', 'mask', 'voice', 'throat', 'fever']
                      if c in query_concepts), None)
        query_terms = set(tokens(expanded_query(query)))
        ranked = []
        for chunk, count, length in zip(self.chunks, self.counts, self.lengths):
            if source_language and chunk['language'] != source_language:
                continue
            if focus in TOPIC_FILTERS and chunk['topic'] not in TOPIC_FILTERS[focus]:
                continue
            if focus and focus not in TOPIC_FILTERS and 'concept_' + focus not in count:
                continue
            score = 0.0
            for term in query_terms:
                frequency = count.get(term, 0)
                if frequency:
                    idf = math.log(1 + (len(self.chunks) - self.df[term] + .5) / (self.df[term] + .5))
                    score += idf * frequency * 2.5 / (frequency + 1.5 * (.25 + .75 * length / self.average))
            if score > 0:
                if focus == 'voice' and 'whisper' in query_terms and 'whisper' in count:
                    # Preserve evidence for the action actually asked about;
                    # generic symptom matches cannot answer a whispering query.
                    score *= 2
                if 'comparison' in query_terms and 'difference' in normalized(chunk['locator']):
                    score *= 1.5
                if focus == 'throat' and chunk['topic'] == 'sore_throat':
                    score *= 1.5
                if 'appointment' in query_terms and 'gp if:' in normalized(chunk['locator']):
                    score *= 1.5
                ranked.append({**chunk, 'retrieval_score': round(score, 5)})
        ranked.sort(key=lambda c: (-c['retrieval_score'], c['id']))
        return ranked[:top_k]
