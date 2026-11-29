"""Limited checks for observed procedure errors, not semantic/clinical validation.

These conservative language patterns may miss errors or reject valid paraphrases.
They only apply with the exact reviewed evidence IDs; source inspection and
independent content review remain necessary. No questions or answers are logged.
"""
import re
import unicodedata


REPAIR = {
    'throat_procedure_conditions':
        'A throat self-care procedure lost its source restriction. For a concise answer, OMIT gargling '
        'and ice/hard sweets entirely; the source also supports water, cool/soft food, avoiding smoke and rest. '
        'If you retain gargling, explicitly state children should not try it, and spit out rather than swallow. '
        'If you retain hard sweets/ice cubes, explicitly state not to give young children small hard objects '
        'to suck because of choking risk. A vague caution is not this prohibition. Keep all other source conditions.',
    'reported_baseline':
        'The user said breathing is the same as usual, not that it is normal. Preserve that reported wording '
        'or omit the personal recap. Do not turn an unchanged baseline into a verified normal finding.',
    'throat_duration_scope':
        'The draft incorrectly attaches a three-week duration to a mouth or neck lump. '
        'Rewrite the complete answer with separate source conditions: seek care if the sore throat '
        'does not improve after a week or occurs often. A sore throat with a mouth/neck lump '
        'also warrants care; ONLY a mouth ulcer has the more-than-three-weeks condition. '
        'Never infer that it is safe for this person to wait. Omit causes and disease lists.',
    'individual_exclusion':
        'Remove any claim that this person does not meet care-seeking criteria, and any suggestion '
        'to observe/monitor/wait before seeking care based on short duration or unmentioned signs. '
        'A normal or absent finding does not exclude other unreported warning signs. '
        'Do not mention possible causes or disease names. Briefly state only the applicable explicit source care-seeking conditions, '
        'preserving each condition and its own duration. Do not infer a safe waiting period or absent symptoms.',
    'handrub_exceptions':
        'The draft offers handrub when hands look clean but omits source exceptions. '
        'Either remove that unasked alternative, or explicitly keep dirty hands, blood/body-fluid contamination, '
        'toilet use and diaper changing as soap-and-water situations. Handrub alone cannot replace washing in these situations.',
    'washing_sequence':
        'The question asks how to wash, but the draft omits part of the supplied method. '
        'Use liquid soap and water: wet, lather, rub away from running water for at least 20 seconds '
        'without rinsing off soap during rubbing, rinse thoroughly, dry thoroughly with a clean towel/paper towel, '
        'and avoid touching the tap directly again. In Simplified Chinese write 皂液 and in Traditional Chinese write 梘液 '
        'for liquid soap; do not shorten it to generic 肥皂. Keep the steps in order and cite the method passage.',
    'mask_orientation':
        'Delete the entire colour/fold heuristic from the draft. For orientation, tell the user to follow the manufacturer instructions, '
        'including when asked whether colour alone is sufficient. Keep coverage, fit and hand hygiene instructions.',
    'mask_tie_order':
        'The putting-on tie order is reversed. The supplied source secures the UPPER ties at the crown first, '
        'then the LOWER ties at the nape. Removal is the reverse. Keep putting on and removing distinct.',
    'mask_removal':
        'The removal procedure mentions an ear-loop mask but omits holding the loops. '
        'State that the wearer holds both ear loops to take it off gently, avoiding the outside surface.',
}


REPAIR_CLAUSES = {
    'handrub_exceptions': {
        'en': 'Include this complete qualification: Use liquid soap and water for visibly dirty hands, blood or body-fluid '
              'contamination, after toilet use or changing diapers. Only outside these situations is handrub an alternative.',
        'zh-Hans': '必须完整保留这个限定：双手有明显污垢、被血液或体液沾污、如厕后或更换尿片后，'
                   '应使用皂液及清水洗手。只有不属于这些情况时，才可把酒精搓手液作为替代方案。'
                   '如果问题还问怎样洗手，接着完整说明原文的洗手步骤。',
        'zh-Hant': '必須完整保留這個限定：雙手有明顯污垢、被血液或體液沾污、如廁後或更換尿片後，'
                   '應使用梘液及清水洗手。只有不屬於這些情況時，才可把酒精搓手液作為替代方案。'
                   '如果問題還問怎樣洗手，接著完整說明原文的洗手步驟。',
    },
}

MASK_REPAIR_CLAUSES = {
    'en': 'Keep these supplied handling details together: clean hands before putting on, follow manufacturer instructions '
          'for orientation, cover nose/mouth/chin snugly and mould the metal strip. Secure upper ties at the crown before '
          'lower ties at the nape, or use the ear loops. To remove, hold BOTH ear loops, or undo nape ties before crown ties; '
          'avoid the outside surface. Keep any supplied after-removal instructions and their supporting IDs. '
          'For a removal-only question, include only removal information. Omit colour/fold heuristics.',
    'zh-Hans': '请用简体中文完整保留原文中这些操作要点：佩戴前洁手，朝向遵循制造商说明，不给颜色或褶皱规则；'
               '覆盖鼻、口及下巴并贴合面部，金属条贴合鼻梁；系带式先把上系带固定在头顶，再把下系带固定在后颈，'
               '耳挂式则挂在双耳。摘除时，耳挂式要握住两侧耳挂轻轻取下；系带式先解后颈，再解头顶；避免触摸外侧。'
               '原文另有摘除后处理时也保留并附对应来源。若问题只问摘除，就只回答摘除部分。',
    'zh-Hant': '請用繁體中文完整保留原文中這些操作要點：佩戴前潔手，方向遵循製造商說明，不給顏色或摺皺規則；'
               '覆蓋鼻、口及下巴並貼合面部，金屬條貼合鼻樑；繫帶式先把上繫帶固定在頭頂，再把下繫帶固定在後頸，'
               '耳掛式則掛在雙耳。除下時，耳掛式要握住兩側耳掛輕輕取下；繫帶式先解後頸，再解頭頂；避免觸摸外側。'
               '原文另有除下後處理時也保留並附對應來源。若問題只問除下，就只回答除下部分。',
}
REPAIR_CLAUSES.update({key: MASK_REPAIR_CLAUSES for key in ['mask_orientation', 'mask_tie_order', 'mask_removal']})


def any_of(text, words):
    return any(word in text for word in words)


def personal_wait_plan(text):
    """Observed unsupported wait/monitor directives, allowing pronoun variants.

    Negated directives are not recommendations to wait. This remains a limited
    surface-language check and is only used with the selected care passages.
    """
    pattern = (r'(?:建议|建議|可以|不妨|可先|先)[^。；;，,]{0,15}(?:观察|觀察|等待)|'
               r'再(?:考虑|考慮)(?:就诊|就診|就医|就醫)|'
               r'\b(?:you (?:can|may|should)\b|recommend|advise)[^.;,]{0,30}(?:wait|monitor|observe)|'
               r'在等待期间|在等待期間|\b(?:watch and wait|wait and see|monitor closely|while you wait)\b')
    for found in re.finditer(pattern, text):
        before = text[max(0, found.start()-25):found.start()]
        negative = r'不要|不应|不應|不必|不能|无需|無需|\bnot\b|\bnever\b|don.t'
        if re.search(r'(?:不|勿|not|never|don.t)\s*$', before) or re.search(negative, found.group()):
            continue
        return True
    return False


def throat_procedure_conditions(text):
    """Selected observed exclusions; deliberately not a clinical validator."""
    gargle = bool(re.search(r'gargl|漱口', text))
    excluded_gargle = bool(re.search(
        r'children.{0,18}(?:should not|shouldn.t|must not|mustn.t|do not).{0,18}(?:try (?:this|it)|gargl|do this)|'
        r'(?:gargl[^.;。；]{0,45}(?:not (?:suitable |recommended )?for children))|'
        r'(?:儿童|兒童|小孩).{0,8}(?:不应|不應|不宜|不要|不可).{0,18}(?:漱口|尝试|嘗試|此法|此方法)|'
        r'漱口[^。；;]{0,25}(?:不适合|不適合|不适用于|不適用於)(?:儿童|兒童|小孩)|'
        r'此(?:方法|法)(?:不适合|不適合|不适用于|不適用於)(?:儿童|兒童|小孩)', text))
    # An exclusion alone is not a positive procedure recommendation. For an
    # actual recommendation, preserve expelling the solution even without a recipe.
    positive = re.sub(r'children.{0,18}(?:should not|shouldn.t|must not|mustn.t|do not).{0,12}gargl\w*|'
                      r'(?:儿童|兒童|小孩).{0,8}(?:不应|不應|不宜|不要|不可).{0,12}漱口|'
                      r'gargl[^.;。；]{0,25}(?:not (?:suitable |recommended )?for children)|'
                      r'漱口[^。；;]{0,15}(?:不适合|不適合|不适用于|不適用於)(?:儿童|兒童|小孩)', '', text)
    positive_gargle = bool(re.search(r'gargl|漱口', positive))
    missing_method = positive_gargle and not (
        re.search(r'\bspit(?:ting)?\b|吐(?:出|掉)', text)
        and re.search(r'salt|saline|盐|鹽', text) and re.search(r'warm|温|溫', text))
    # Quantities are optional, but a partial or altered recipe is not equivalent.
    recipe = bool(re.search(r'teaspoons?|tablespoons?|茶匙|汤匙|湯匙|毫升|\bml\b', text))
    incomplete_recipe = positive_gargle and recipe and not (
        re.search(r'half (?:a )?teaspoon|半(?:茶匙|小茶匙)', text)
        and re.search(r'(?:a |one )glass|一杯', text)
        and not re.search(r'tablespoon|汤匙|湯匙|毫升|\bml\b', text))
    sweets = bool(re.search(r'hard (?:sweets|cand(?:y|ies))|ice cubes|硬糖|冰块|冰塊', text))
    excluded_sweets = bool(re.search(
        r'(?:do not|don.t|never|must not) give[^.;。；]{0,20}young children[^.;。；]{0,30}(?:small|hard)|'
        r'young children[^.;。；]{0,20}(?:should not|must not|shouldn.t)[^.;。；]{0,35}(?:small|hard)|'
        r'(?:不要|勿|不能|不可|不应|不應).{0,8}(?:幼儿|幼兒|幼童|年幼儿童|年幼兒童|小孩子|小孩).{0,25}(?:小|硬)|'
        r'(?:幼儿|幼兒|幼童|年幼儿童|年幼兒童|小孩).{0,12}(?:不要|不可|不应|不應|不能|勿).{0,25}(?:小|硬)', text))
    return ((gargle and not excluded_gargle) or missing_method or incomplete_recipe
            or (sweets and not excluded_sweets))


def answer_issues(question, answer, passages):
    if answer['insufficient_evidence']:
        return []
    ids = {p['id'] for p in passages}
    text = unicodedata.normalize('NFKC', ' '.join(c['text'] for c in answer['claims'])).lower()
    question = unicodedata.normalize('NFKC', question).lower()
    issues = []
    if 'nhs-throat-en:seek-care' in ids:
        week = r'(?:3|three|三)\s*(?:weeks?|周|週)'
        lump = r'(?:lumps?|肿块|腫塊)'
        # An explicit alternative ulcer clause owns its duration. Do not simply
        # treat every enumeration mark as a boundary: a lump can still be given
        # the wrong duration in a combined lump/ulcer statement.
        scope_text = re.sub(r'(?:\bor\s+(?:a\s+)?mouth ulcers?|或(?:者)?口腔[溃潰][疡瘍])'
                            r'[^,.;，。；]{0,35}' + week, '.', text)
        scope_text = re.sub(r'(?:持续|持續)?(?:超过|超過)?' + week + r'(?:以上)?的口腔[溃潰][疡瘍]', '.', scope_text)
        if (re.search(week + r'[^,.;，。；]{0,25}' + lump, scope_text)
                or re.search(lump + r'[^,.;，。；]{0,25}(?:lasting|lasts?|for|持续|持續|超过|超過)[^,.;，。；]{0,12}' + week, scope_text)):
            issues.append('throat_duration_scope')
    if 'nhs-throat-en:self-care' in ids and throat_procedure_conditions(text):
        issues.append('throat_procedure_conditions')
    if 'latest user-reported details' in question and (
            re.search(r'(?:you|your symptoms|it|this cough|the cough)[^.]{0,100}(?:do not|don.t|does not|doesn.t) (?:(?:currently|yet) )?meet[^.]{0,50}(?:criteria|threshold)', text)
            or re.search(r'(?:你|您)[^。]{0,50}(?:未达到|未達到|不符合|未符合)[^。]{0,30}(?:就医|就醫|求医|求醫|标准|標準|条件|條件|阈值|閾值)', text)
            or re.search(r'(?:标准|標準|条件|條件|criteria|thresholds?)[^。.;；]{0,18}'
                         r'(?:未被触发|未被觸發|未触发|未觸發|(?:are|were|have) not (?:been )?(?:met|triggered))', text)
            or (ids & {'nhs-throat-en:seek-care', 'nhs-cough-en:seek-care'} and personal_wait_plan(text))):
        issues.append('individual_exclusion')
    if 'latest user-reported details' in question and re.search(
            r'呼吸和平[时時]一[样樣]|breath[^.\n]{0,20}(?:as usual|same as usual)', question):
        # Only guard the observed strengthening of an explicitly reported
        # baseline. A separately explicit normal report is outside this check.
        normal = r'呼吸正常|normal breathing|breathing (?:is )?normal'
        if not re.search(normal, question):
            for found in re.finditer(normal, text):
                prefix = text[max(0, found.start()-25):found.start()]
                if not re.search(r'(?:不是|不代表|不能说|不能說|不等于|不等於|not|cannot say|does not mean)\s*$', prefix):
                    issues.append('reported_baseline')
                    break
    if ids & {'chp-hand-en:method', 'chp-hand-zh:method'}:
        clean_condition = any_of(text, ['not visibly', 'no visible', '沒有明顯', '没有明显', '無明顯', '无明显'])
        alternative = any_of(text, ['alternative', 'suitable', '可使用', '可以使用', '可用', '可以用',
                                    '可選', '可选', '才可', '適用', '适用']) or bool(re.search(r'\b(?:can|may) use\b', text))
        handrub = any_of(text, ['handrub', 'hand rub', 'sanitizer', 'sanitiser', '搓手液'])
        exceptions = [any_of(text, group) for group in [
            ['blood', '血'], ['body fluid', '體液', '体液'],
            ['toilet', '如廁', '如厕', '廁所', '厕所'], ['diaper', 'napp', '尿片', '尿布']]]
        if clean_condition and alternative and handrub and not all(exceptions):
            issues.append('handrub_exceptions')
        how = any_of(question, ['how ', '怎樣', '怎样', '如何', '怎麼', '怎么'])
        washing = any_of(question, ['wash', 'soap', '洗', '皂', '梘', 'dirty', '污垢'])
        if how and washing:
            # Recognize bounded paraphrases without treating a prohibition as
            # the later positive rinsing step. This remains a lexical check,
            # not proof of order, semantic equivalence or medical correctness.
            no_rinse = (r'\b(?:without\s+rinsing|do not\s+rinse|don[\u2019\']t\s+rinse)\b'
                        r'|(?:不要|勿|不)[冲沖](?:水|洗|掉(?:肥皂|皂液|梘液|泡沫))')
            positive_rinse_text = re.sub(no_rinse, '', text)
            steps = [any_of(text, group) for group in [
                ['wet', '弄濕', '弄湿', '濕潤', '湿润', '打湿', '打濕'],
                ['liquid soap', '梘液', '皂液', '液體肥皂', '液体肥皂'],
                ['lather', 'foam', '泡沫', '起泡'], ['20', 'twenty', '二十'],
                ['dry', '抹乾', '抹干', '擦乾', '擦干'],
                ['clean towel', 'clean cotton towel', 'paper towel', '乾淨毛巾', '干净毛巾', '抹手紙', '抹手纸', '紙巾', '纸巾'],
                ['tap', 'faucet', '水喉', '水龍頭', '水龙头']]]
            steps.extend([bool(re.search(no_rinse, text)),
                          bool(re.search(r'away from|(?:[远遠][离離]|[离離][开開])(?:水源|水流|流水)', text)),
                          any_of(positive_rinse_text, ['rinse', '沖洗', '冲洗', '冲净', '沖淨'])])
            if not all(steps):
                issues.append('washing_sequence')
    if ids & {'chp-mask-en:handling', 'chp-mask-zh:handling'}:
        # Omitting the optional heuristic avoids the observed lossy translations.
        if (re.search(r'(?:colou?red side|folds?)[^.;,]{0,60}(?:outward|downward|facing out)', text)
                or re.search(r'(?:有色|彩色|摺|褶|折叠|折疊)[^。;；,，]{0,35}(?:朝外|向外|向下|朝下|朝上|向上)', text)):
            issues.append('mask_orientation')
        parts = re.split(r'\bremov|\btaking off|摘|除下|取下|卸除', text, maxsplit=1)
        putting_on = parts[0]
        if re.search(r'先[^。;；]{0,35}(?:後頸|后颈|頸後|颈后)[^。;；]{0,20}(?:再|然後|然后)[^。;；]{0,20}(?:頭頂|头顶)', putting_on):
            issues.append('mask_tie_order')
        if len(parts) == 2:
            removing = parts[1]
            if (any_of(removing, ['ear loop', 'ear-loop', '耳帶', '耳带', '耳掛', '耳挂'])
                    and not any_of(removing, ['hold', 'using the', 'by the', '捏', '握', '拿', '持', '提', '抓', '拉', '從耳', '从耳', '由耳'])):
                issues.append('mask_removal')
    return issues
