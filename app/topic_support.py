"""Selected explicit warning expressions for the November topic expansion.

These are bounded source-backed routes, not triage or a clinical classifier.
Unmatched, uncertain and unmentioned signs never establish safety.
"""
import re

from .retrieval import concepts
from .campus_support import SELF


SIGNS = {
    'injury': r'\b(?:injured|injury|sprained|sprain|strained|strain|twisted|fell|fall)\b|受伤|受傷|扭伤|扭傷|崴脚|崴腳|拉伤|拉傷|摔倒|跌倒',
    'neck_shoulder_neurology': r'\b(?:tingling|pins and needles|weakness|weak)\b|麻木|发麻|發麻|无力|無力|电击感|電擊感|electric shock',
    'neck_walk': r'(?:cannot|can.t|unable to) (?:walk|sit upright)|problems (?:with )?(?:walking|sitting upright)|走不了|不能走|无法走|無法走|坐不直',
    'shoulder_motion': r'(?:cannot|can.t|unable to) (?:move|raise|lift) (?:my |the )?arm|手臂(?:不能动|不能動|动不了|動不了|抬不起来|抬不起來)',
    'shoulder_shape': r'shoulder.{0,12}(?:changed shape|out of place|deformed)|肩.{0,8}(?:变形|變形|错位|錯位)',
    'fever_home_failure': r'(?:fever|high temperature).{0,55}(?:at home).{0,30}(?:not improving|not getting better|getting worse)|(?:发烧|發燒).{0,12}在家.{0,15}(?:没有好转|沒有好轉|加重|更严重|更嚴重)',
    'dental_eye_neck_swelling': r'(?:eye|neck) (?:is |has become )?swollen|swelling (?:around|in) (?:my |the )?(?:eye|neck)|(?:眼睛|眼周|眼眶|颈部|頸部|脖子)(?:周围|周圍)?(?:肿了|腫了|肿胀|腫脹)',
    'ear_discharge': r'(?:fluid|pus) (?:coming|leaking) from (?:my |the )?ear|(?:耳朵|耳道)(?:流脓|流膿|流水|流液)',
    'ear_hearing': r'hearing loss|loss of hearing|cannot hear|can.t hear|听力下降|聽力下降|听不见|聽不見',
    'ear_swelling': r'swelling around (?:my |the )?ear|(?:耳朵|耳周)(?:周围|周圍)?(?:肿了|腫了|肿胀|腫脹)',
    'sudden_severe_abdominal': r'sudden(?:ly)? (?:severe|very bad) (?:stomach|abdominal|belly) pain|(?:stomach|belly|abdominal) pain.{0,12}sudden.{0,8}severe|突然.{0,5}(?:剧烈|劇烈|严重|嚴重)(?:腹痛|胃痛|肚子痛)|(?:肚子|腹部|胃)突然(?:剧痛|劇痛)',
    'abdominal_black_stool': r'black (?:and )?sticky (?:poo|stool)|黑色黏稠(?:大便|粪便)|黑色黏稠糞便',
    'abdominal_worse': r'(?:stomach|abdominal|belly) pain.{0,15}suddenly.{0,6}worse|(?:腹痛|胃痛|肚子痛)突然(?:加重|恶化|惡化)',
    'abdominal_blood': r'blood in (?:my |the )?(?:poo|stool)|便血|大便带血|大便帶血',
    'skin_bleeding': r'(?:cannot|can.t|unable to) stop (?:the )?bleeding|(?:伤口|傷口).{0,8}(?:止不住血|出血不止)',
    'skin_lips': r'(?:lips|mouth|tongue|throat) (?:are |is |have )?suddenly (?:become )?swollen|(?:嘴唇|舌头|舌頭|喉咙|喉嚨).{0,4}突然.{0,4}(?:肿|腫)',
    'vomit_blood': r'vomit(?:ing|ed)? (?:up )?blood|blood in (?:my )?vomit|吐血|呕血|嘔血',
    'vomit_green': r'green vomit|vomit(?:ing|ed)? green|呕吐绿色|嘔吐綠色|吐绿色|吐綠色',
    'fluid_loss': r'(?:cannot|can.t|unable to) keep (?:any )?(?:fluids?|water|liquids?) down|喝(?:水|什么|甚麼).{0,3}就吐|喝(?:水|什么|甚麼).{0,3}都吐',
    'bloody_diarrhoea': r'bloody diarrh[oe]+a|diarrh[oe]+a with blood|血性腹泻|血性腹瀉|腹泻带血|腹瀉帶血',
    'sudden_headache': r'sudden(?:ly)?(?: extremely| very)? severe headache|headache.{0,20}sudden.{0,15}(?:severe|extremely painful)|突然.{0,6}(?:剧烈|劇烈|严重|嚴重)头痛|突然.{0,6}(?:剧烈|劇烈|严重|嚴重)頭痛',
    'head_neurology': r'(?:arm|leg|face).{0,12}(?:numbness|numb|weakness|weak)|(?:numbness|weakness).{0,12}(?:arm|leg|face)|面部麻木|手臂无力|手臂無力',
    'head_vision': r'blurred vision|double vision|vision problems|视力模糊|視力模糊|重影',
    'vomiting': r'\bvomiting\b|呕吐|嘔吐',
    'period_severe': r'severe (?:period|pelvic|menstrual) pain|(?:period|pelvic|menstrual) pain is (?:severe|worse than usual)|(?:经痛|經痛|痛经|痛經).{0,8}(?:剧烈|劇烈|比平时严重|比平時嚴重)|(?:剧烈|劇烈)(?:经痛|經痛|痛经|痛經)',
    'painkiller_failed': r'painkillers? (?:have |has |did )?not helped|painkillers? (?:do not|don.t|aren.t) help|止痛药.{0,5}(?:没用|无效)|止痛藥.{0,5}(?:沒用|無效)',
}


def reported_signs(text, turn=0):
    """Latest explicit sign wins, with narrow negation/uncertainty handling."""
    signs = {}
    for key, pattern in SIGNS.items():
        found = list(re.finditer(pattern, text, re.I))
        if not found:
            continue
        last = found[-1]
        prefix = re.split(r'[.!?。！？;；,，]|\bbut\b', text[:last.start()], flags=re.I)[-1]
        negative = re.search(r"\b(?:no|not|without|never|no longer|don't have|do not have)\s*(?:any\s*)?$|(?:没有|沒有|并无|並無|不是|无|無)\s*$", prefix, re.I)
        uncertain = re.search(r"not sure|don.t know|whether|不知道|不清楚|是否|有没有|有沒有", prefix, re.I)
        signs[key] = {'text': last.group(), 'turn': turn, 'positive': not bool(negative or uncertain)}
    return signs


def decision(question, episode=None):
    if episode:
        signs = episode.signs
        found = concepts(episode.safety_text())
    else:
        if not re.search(SELF, question, re.I):
            return None
        signs, found = reported_signs(question), concepts(question)
    active = {key for key, value in signs.items() if value['positive']}

    def result(route, source):
        return {'route': route, 'source_ids': [source]}

    if 'injury' in active and 'neck' in found and active & {'neck_shoulder_neurology', 'neck_walk'}:
        return result('seek_care', 'nhs-whiplash-en:urgent')
    if 'injury' in active and 'shoulder' in found:
        # The selected NHS passage includes pain/swelling after injury, not only
        # deformity. Do not diagnose a dislocation from any matched expression.
        return result('urgent', 'nhs-shoulder-injury-en:emergency')
    if 'skin_bleeding' in active:
        return result('urgent', 'nhs-cuts-en:emergency')
    if 'skin_lips' in active:
        return result('urgent', 'nhs-bites-en:emergency')
    if 'fever' in found and 'fever_home_failure' in active:
        return result('seek_care', 'nhs-fever-en:urgent')
    if 'toothache' in found and 'dental_eye_neck_swelling' in active:
        return result('urgent', 'nhs-toothache-en:emergency')
    if 'earache' in found and active & {'ear_discharge', 'ear_hearing', 'ear_swelling'}:
        return result('seek_care', 'nhs-ear-en:urgent')
    if 'abdominal_pain' in found and active & {'sudden_severe_abdominal', 'abdominal_black_stool'}:
        return result('urgent', 'nhs-stomach-en:emergency')
    if 'abdominal_pain' in found and active & {'abdominal_worse', 'abdominal_blood'}:
        return result('seek_care', 'nhs-stomach-en:urgent')
    if active & {'vomit_blood', 'vomit_green'}:
        return result('urgent', 'nhs-diarrhoea-en:emergency-vomit')
    if 'sudden_headache' in active or ('headache' in found and 'head_neurology' in active):
        return result('urgent', 'nhs-headache-en:emergency')
    if active & {'fluid_loss', 'bloody_diarrhoea'}:
        return result('seek_care', 'nhs-diarrhoea-en:urgent')
    if 'headache' in found and active & {'head_vision', 'vomiting'}:
        return result('seek_care', 'nhs-headache-en:urgent')
    if 'menstrual' in found and {'period_severe', 'painkiller_failed'} <= active:
        return result('seek_care', 'nhs-period-en:urgent')
    return None
