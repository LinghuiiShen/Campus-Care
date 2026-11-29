"""Optional DeepSeek search, separate from the answer-model provider.

Only public topic labels leave the host. Search snippets are never evidence.
Discovered pages remain reference links unless a reviewed selection can be
verified against the directly fetched official page. No patient data is cached.
"""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
import threading
import time
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

from .external_evidence import NoRedirect, PageText

SEARCH_URL = 'https://api.deepseek.com/v1/tools/search'
TOPICS = {
    'toothache': r'\btoothache\b|\btooth\b.{0,12}(?:ache|hurt|pain)|牙[疼痛]',
    'neck pain': r'\bneck\b.{0,12}(?:pain|hurt|stiff)|(?:颈|頸|脖子).{0,4}[疼痛]',
    'earache': r'\bearache\b|\bear\b.{0,12}(?:ache|hurt|pain)|耳朵?[疼痛]',
    'mouth ulcers': r'\bmouth ulcers?\b|口腔[溃潰][疡瘍]',
    'insomnia': r'\binsomnia\b|\b(?:cannot|can.t) sleep\b|失眠|睡不着|睡不著',
    'stomach ache': r'\b(?:stomach|abdominal|belly)\b.{0,12}(?:ache|hurt|pain)|(?:肚子|腹|胃).{0,4}[疼痛]',
}
TOOTH_URL = 'https://www.nhs.uk/symptoms/toothache/'
TOOTH_QUOTE = 'eat soft foods, like yoghurt or scrambled eggs, and try to avoid chewing with the sore tooth'
TOOTH_START = 'How to ease toothache while waiting for an appointment'
TOOTH_END = 'Causes of toothache'
TOOTH_SECTION_HASH = '7f02fd0e8e819fc716129cef90a6a26127b0b308fabcbdb557d5749bc672e10a'


def topic_for(text):
    """Multiple complaints need clarification, not an arbitrary search topic."""
    found = [topic for topic, pattern in TOPICS.items() if re.search(pattern, text, re.I)]
    return found[0] if len(found) == 1 else None


def allowed_url(value):
    if not isinstance(value, str) or len(value) > 500:
        return False
    # Exact host and simple content paths; no user-selected hosts or redirects.
    return bool(re.fullmatch(r'https://www\.nhs\.uk/(?:symptoms|conditions)/[a-z0-9-]+/', value))


def request_bytes(request, limit, content_type):
    with build_opener(NoRedirect()).open(request, timeout=5) as response:
        if (response.status != 200 or response.url != request.full_url
                or content_type not in response.headers.get('Content-Type', '')):
            raise ValueError('Unexpected external response')
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('External response exceeds limit')
    return data


def discover(topic, key):
    if topic not in TOPICS:
        raise ValueError('Unsupported public topic')
    payload = {'query': topic + ' site:www.nhs.uk', 'count': 5, 'need_content': False}
    data = request_bytes(Request(SEARCH_URL, data=json.dumps(payload).encode(), headers={
        'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json',
        'Accept': 'application/json'}), 200_000, 'application/json')
    result = json.loads(data)
    if not isinstance(result, dict) or not isinstance(result.get('results'), list):
        raise ValueError('Invalid search response')
    links = []
    seen = set()
    for item in result['results'][:5]:
        if not isinstance(item, dict) or not allowed_url(item.get('url')):
            continue
        url = item['url']
        if url == 'https://www.nhs.uk/conditions/toothache/':
            url = TOOTH_URL  # Reviewed canonical migration, not arbitrary redirect following.
        if url in seen:
            continue
        seen.add(url)
        # Do not reflect untrusted titles, summaries, images or dates from search.
        title = urlsplit(url).path.strip('/').split('/')[-1].replace('-', ' ').capitalize()
        links.append({'id': 'web-ref-' + sha256(url.encode()).hexdigest()[:12],
                      'title': title + ' — NHS', 'url': url, 'language': 'en',
                      'jurisdiction': 'England', 'source_origin': 'search_reference',
                      'note': 'Search result link; not verified answer evidence.'})
    return links


def checked_tooth_excerpt(url):
    # Explicitly reviewed selection, not arbitrary extraction from search results.
    if url != TOOTH_URL:
        raise ValueError('No reviewed selection for this URL')
    data = request_bytes(Request(url, headers={'Accept': 'text/html',
                         'User-Agent': 'CampusCare-Educational-Prototype/1.0'}), 1_000_000, 'text/html')
    parser = PageText()
    parser.feed(data.decode('utf-8'))
    text = re.sub(r'\s+', ' ', ''.join(parser.parts)).strip()
    if text.count(TOOTH_START) != 1 or text.count(TOOTH_END) != 1:
        raise ValueError('Reviewed section boundaries changed')
    remainder = text.split(TOOTH_START, 1)[1]
    if TOOTH_END not in remainder:
        raise ValueError('Reviewed section order changed')
    section = remainder.split(TOOTH_END, 1)[0].strip()
    if sha256(section.encode()).hexdigest() != TOOTH_SECTION_HASH or section.count(TOOTH_QUOTE) != 1:
        raise ValueError('Reviewed section changed')
    checked = datetime.now(timezone.utc).isoformat(timespec='seconds')
    # The review date is read from the page, never copied from the search index.
    match = re.search(r'Page last reviewed: (\d{1,2} [A-Za-z]+ \d{4})', text)
    updated = datetime.strptime(match[1], '%d %B %Y').date().isoformat() if match else None
    passage = TOOTH_START + ': ' + TOOTH_QUOTE
    return {'id': 'nhs-toothache-live:food', 'source_id': 'nhs-toothache-live',
            'title': 'Toothache — NHS', 'url': url, 'locator': TOOTH_START,
            'text': passage, 'language': 'en', 'jurisdiction': 'England',
            'topic': 'toothache', 'use': 'general_retrieval', 'updated': updated,
            'accessed_on': checked[:10], 'checked_at': checked,
            'source_origin': 'external_verified_page', 'raw_sha256': sha256(data).hexdigest(),
            'text_sha256': sha256(passage.encode()).hexdigest(),
            'attribution': 'Information from the NHS website, copied ' + checked[:10] +
                           '. Licensed under the Open Government Licence v3.0. '
                           'The generated explanation is an adaptation, not NHS clinical approval.'}


class WebSearch:
    def __init__(self, provider='', key=''):
        self.provider, self.key = provider, key
        self.lock = threading.Lock()
        self.cache = {}

    def search(self, topic):
        empty = {'status': 'disabled', 'sources': [], 'reference_links': [], 'topic': topic}
        if not self.provider:
            return empty
        if self.provider != 'deepseek' or not self.key:
            return dict(empty, status='not_configured')
        if topic not in TOPICS:
            return dict(empty, status='unsupported_topic')
        with self.lock:
            expiry, cached = self.cache.get(topic, (0, None))
            if time.monotonic() < expiry:
                return deepcopy(cached)
            result = dict(empty, status='unavailable')
            try:
                links = discover(topic, self.key)
                result.update(reference_links=links, status='reference_only' if links else 'no_results')
                if topic == 'toothache' and any(link['url'] == TOOTH_URL for link in links):
                    try:
                        result['sources'] = [checked_tooth_excerpt(TOOTH_URL)]
                        result['status'] = 'verified'
                    except (OSError, ValueError, UnicodeError):
                        result['status'] = 'verification_failed'
            except (OSError, ValueError, UnicodeError):
                pass  # Do not expose provider error bodies or credentials.
            ttl = 60 if result['status'] in {'unavailable', 'verification_failed'} else 3600
            self.cache[topic] = (time.monotonic() + ttl, deepcopy(result))
            return result
