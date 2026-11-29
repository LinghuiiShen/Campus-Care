"""Opt-in, fixed official-page supplement; not open-web search or model memory.

No user text leaves the host. Only the reviewed short quotation is eligible as
evidence, and only after it is found on the fetched page. Page instructions,
links and other text never reach the model. Public evidence is cached in RAM.
"""
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import re
import threading
import time
from urllib.request import Request, HTTPRedirectHandler, build_opener

URL = 'https://www.leicspart.nhs.uk/msk-physiotherapy-resources-getting-started/lower-limb/leg/'
QUOTE = 'Change your activity levels – do not rest completely, but try doing a bit less for a short time'
SOURCE_ID = 'lpt-leg-external:activity'
# Reviewed surrounding Self Help section, not just an isolated matching phrase.
# Changed conditions require review before the excerpt can be used again.
SECTION_SHA256 = '7cbdb528a2af22b6026dae7ba72623c5387dd410483c0be2737254e75ab23c90'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class PageText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style'}:
            self.hidden += 1
        if tag in {'p', 'li', 'div', 'h1', 'h2', 'h3', 'br'}:
            self.parts.append(' ')

    def handle_endtag(self, tag):
        if tag in {'script', 'style'}:
            self.hidden = max(0, self.hidden - 1)
        self.parts.append(' ')

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def fetch_leg_excerpt():
    request = Request(URL, headers={'User-Agent': 'CampusCare-Educational-Prototype/1.0',
                                   'Accept': 'text/html', 'Accept-Encoding': 'identity'})
    with build_opener(NoRedirect()).open(request, timeout=5) as response:
        if response.status != 200 or response.url != URL or 'text/html' not in response.headers.get('Content-Type', ''):
            raise ValueError('Unexpected official page response')
        data = response.read(1_000_001)
    if len(data) > 1_000_000:
        raise ValueError('Official page exceeds size limit')
    parser = PageText()
    parser.feed(data.decode('utf-8'))
    text = re.sub(r'\s+', ' ', ''.join(parser.parts)).strip()
    if 'Leg, Thigh or Calf' not in text or text.count(QUOTE) != 1:
        raise ValueError('Reviewed quotation changed or missing')
    start, end = 'Self Help', 'Should I refer myself to Physiotherapy?'
    if text.count(start) != 1 or text.count(end) != 1 or end not in text.split(start, 1)[1]:
        raise ValueError('Reviewed section boundaries changed')
    section = text.split(start, 1)[1].split(end, 1)[0].strip()
    if sha256(section.encode()).hexdigest() != SECTION_SHA256:
        raise ValueError('Surrounding advice changed; review required')
    checked = datetime.now(timezone.utc).isoformat(timespec='seconds')
    return {'id': SOURCE_ID, 'source_id': 'lpt-leg-external',
            'title': 'Leg, Thigh or Calf — Leicestershire Partnership NHS Trust',
            'url': URL, 'locator': 'Self Help: activity adjustment (short quotation)',
            'language': 'en', 'jurisdiction': 'England', 'topic': 'leg_information',
            'use': 'general_retrieval', 'updated': None, 'accessed_on': checked[:10],
            'checked_at': checked, 'source_origin': 'external_verified_page',
            'raw_sha256': sha256(data).hexdigest(), 'text_sha256': sha256(QUOTE.encode()).hexdigest(),
            'text': QUOTE,
            'attribution': 'Short quotation from Leicestershire Partnership NHS Trust. Copyright remains with the publisher. '
                           'Page review date not stated. This is a checked external page, not an indexed corpus document.'}


class ExternalEvidence:
    def __init__(self):
        self.lock = threading.Lock()
        self.expires = 0
        self.result = ([], 'not_checked')

    def leg(self):
        with self.lock:
            if time.monotonic() >= self.expires:
                try:
                    self.result = ([fetch_leg_excerpt()], 'verified')
                    ttl = 3600
                except (OSError, ValueError, UnicodeError):
                    self.result = ([], 'unavailable')
                    ttl = 60
                self.expires = time.monotonic() + ttl
            return ([dict(p) for p in self.result[0]], self.result[1])
