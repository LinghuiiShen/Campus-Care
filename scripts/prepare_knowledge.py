#!/usr/bin/env python3
"""Download explicit sources or rebuild traceable excerpts from cached snapshots.

Offline rebuilding uses the standard library and Poppler's pdftotext.
Fetching additionally uses requests. No LLM calls or credentials.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
BLOCK = set('p div section article h1 h2 h3 h4 ul ol li summary details tr table caption'.split())
SKIP = {'script', 'style', 'nav', 'header', 'footer', 'svg', 'video', 'audio', 'figure'}


class Node:
    def __init__(self, tag, attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    def find(self, tag):
        for child in self.children:
            if isinstance(child, Node):
                if child.tag == tag:
                    yield child
                yield from child.find(tag)

    def text(self):
        if self.tag in SKIP:
            return ''
        out = ''.join(c.text() if isinstance(c, Node) else c for c in self.children)
        if self.tag in {'td', 'th'}:
            # Keep table rows and column ordering intact.
            return re.sub(r'\s+', ' ', out).strip() + ' | '
        if self.tag == 'tr':
            return '\n' + re.sub(r'\s+', ' ', out).strip().rstrip('| ') + '\n'
        return ('\n' + out + '\n') if self.tag in BLOCK else out


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('root')
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs)
        self.stack[-1].children.append(n)
        if tag not in VOID:
            self.stack.append(n)
        elif tag in {'br', 'hr'}:
            self.stack[-1].children.append('\n')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def clean(text):
    lines = [re.sub(r'[\t \u00a0]+', ' ', x).strip() for x in text.splitlines()]
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse_html(data):
    tree = Tree()
    tree.feed(data.decode('utf-8-sig'))
    return tree.root


def extract(source, data):
    if source['format'] == 'pdf':
        text = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', '-', '-'],
                              input=data, capture_output=True, check=True).stdout.decode('utf-8')
        pages = text.split('\f')
        result = []
        for selection in source['selections']:
            page = selection['page']
            content = clean(pages[page - 1])
            if marker := selection.get('end_before'):
                if marker not in content:
                    raise ValueError(f"{source['id']}: missing PDF boundary {marker!r}")
                content = content.split(marker, 1)[0].strip()
            content = re.sub(r'\n\s*\d+\s*$', '', content).strip()
            content = re.sub(r'(?m)^(?:Image \d(?: Image \d)*|圖[一二三四五](?: 圖[一二三四五])*)$', '', content).strip()
            result.append((selection, f'PDF page {page}', content))
        return clean(text), result

    tree = parse_html(data)
    if source['license'] == 'hse_ogl':
        # HSE dates are page-update dates, not clinical review dates.
        whole = clean(tree.text())
        if not re.search(r'(?:Updated:\s*)?' + re.escape(source['updated']) + r'\s*$', whole):
            raise ValueError('HSE page update date changed; review registry')
        mains = list(tree.find('main'))
        if len(mains) != 1:
            raise ValueError('Expected one HSE main element')
        text, result = clean(mains[0].text()), []
        for selection in source['selections']:
            start, end = selection['literal_start'], selection['literal_end']
            if text.count(start) != 1 or end not in text.split(start, 1)[1]:
                raise ValueError('Missing/non-unique HSE selection boundary')
            result.append((selection, selection['locator'], text[text.index(start):].split(end, 1)[0].strip()))
        return text, result
    if source['license'] == 'nlm_topic_public_domain':
        from datetime import datetime
        dates = re.findall(r'Last updated (\w+ \d{1,2}, \d{4})', data.decode('utf-8'))
        if len(dates) != 1 or datetime.strptime(dates[0], '%B %d, %Y').date().isoformat() != source['updated']:
            raise ValueError('MedlinePlus summary update date changed; review registry')
        summaries = [n for n in tree.find('div') if n.attrs.get('id') == 'topic-summary']
        if len(summaries) != 1:
            raise ValueError('Expected one MedlinePlus topic summary')
        text, result = clean(summaries[0].text()), []
        for selection in source['selections']:
            start, end = selection['literal_start'], selection['literal_end']
            if text.count(start) != 1 or end not in text.split(start, 1)[1]:
                raise ValueError('Missing MedlinePlus selection boundary')
            result.append((selection, selection['locator'], text[text.index(start):].split(end, 1)[0].strip()))
        return text, result
    if source['license'] == 'niams_public_domain':
        whole_text = clean(tree.text())
        if 'Last Reviewed:\n\nSeptember 2024' not in whole_text or source['updated'] != '2024-09':
            raise ValueError(f"{source['id']}: NIAMS review date changed; review registry")
        mains = list(tree.find('main'))
        if len(mains) != 1:
            raise ValueError(f"{source['id']}: expected one main element")
        text = clean(mains[0].text())
        result = []
        for selection in source['selections']:
            start, end = selection['start_at'], selection['end_before']
            if text.count(start) != 1 or end not in text[text.index(start):]:
                raise ValueError(f"{source['id']}: missing or non-unique literal boundaries")
            excerpt = text[text.index(start):].split(end, 1)[0].strip()
            result.append((selection, selection['locator'], excerpt))
        return text, result
    if source['license'] == 'cdc_materials':
        dates = [n.attrs.get('content', '') for n in tree.find('meta')
                 if n.attrs.get('name') == 'DC.date']
        if len(dates) != 1 or dates[0][:10] != source['updated']:
            raise ValueError(f"{source['id']}: CDC date changed; review registry")
        sections = [n for n in tree.find('div')
                    if 'dfe-section' in n.attrs.get('class', '').split()]
        result = []
        for selection in source['selections']:
            matches = [n for n in sections if selection['contains'] in clean(n.text())]
            if len(matches) != 1:
                raise ValueError(f"{source['id']}: CDC section no longer unique")
            text = clean(matches[0].text())
            if marker := selection.get('end_before'):
                if marker not in text:
                    raise ValueError(f"{source['id']}: missing CDC boundary")
                text = text.split(marker, 1)[0].strip()
            result.append((selection, selection['contains'], text))
        return '\n\n'.join(clean(n.text()) for n in sections), result
    articles = list(tree.find('article'))
    if len(articles) != 1:
        raise ValueError(f"{source['id']}: expected exactly one article")
    article = articles[0]
    whole_text = clean(tree.text())
    # Check page dates, not separate video/media review dates.
    for label, expected in [('Page last reviewed:', source['updated']),
                            ('Next review due:', source['next_review_due'])]:
        match = re.search(re.escape(label) + r'\s*(\d{1,2} \w+ \d{4})', whole_text)
        if not match:
            raise ValueError(f"{source['id']}: missing {label}")
        from datetime import datetime
        actual = datetime.strptime(match[1], '%d %B %Y').date().isoformat()
        if actual != expected:
            raise ValueError(f"{source['id']}: {label} changed: {actual}; review registry before rebuilding")

    sections = [(node, clean(node.text())) for node in article.find('section')]
    result = []
    for selection in source['selections']:
        if start := selection.get('literal_start'):
            # Reviewed contiguous boundaries support lists split around child,
            # medication or regional-service text without paraphrasing evidence.
            article_text = clean(article.text())
            end = selection['literal_end']
            if article_text.count(start) != 1 or end not in article_text.split(start, 1)[1]:
                raise ValueError(f"{source['id']}: missing/non-unique literal selection")
            text = article_text[article_text.index(start):].split(end, 1)[0].strip()
            result.append((selection, selection['locator'], text))
            continue
        matches = [(node, text) for node, text in sections if selection['contains'] in text]
        if 'occurrence' in selection:
            matches = matches[selection['occurrence']:selection['occurrence'] + 1]
        if len(matches) != 1:
            raise ValueError(f"{source['id']}: selector {selection['contains']!r} matched {len(matches)} sections")
        node, text = matches[0]
        if marker := selection.get('start_at'):
            if marker not in text:
                raise ValueError(f"{source['id']}: missing HTML start boundary {marker!r}")
            text = text[text.index(marker):]
        if marker := selection.get('end_before'):
            if marker not in text:
                raise ValueError(f"{source['id']}: missing HTML boundary {marker!r}")
            text = text.split(marker, 1)[0].strip()
        headings = [h for tag in ['h2', 'h3', 'summary'] for h in node.find(tag)]
        locator = selection.get('locator') or (clean(headings[0].text()) if headings else selection['key'])
        result.append((selection, locator, text))
    return clean(article.text()), result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='Fetch only missing snapshots; existing snapshots stay unchanged')
    args = parser.parse_args()
    registry = json.loads((ROOT / 'knowledge/sources.json').read_text())
    raw = ROOT / 'knowledge/raw'
    documents = ROOT / 'knowledge/documents'
    raw.mkdir(parents=True, exist_ok=True)
    documents.mkdir(parents=True, exist_ok=True)
    chunks, manifest = [], []
    for source in registry['sources']:
        path = raw / (source['id'] + '.' + source['format'])
        record_path = path.with_suffix(path.suffix + '.metadata.json')
        if not path.exists():
            if not args.fetch:
                raise FileNotFoundError(f'{path}: run with --fetch to collect source')
            import requests
            with requests.get(source['url'], timeout=30) as response:
                response.raise_for_status()
                data = response.content
                info = {'requested_url': source['url'], 'resolved_url': response.url,
                        'accessed_on': registry['as_of'], 'timezone': registry['timezone'],
                        'content_type': response.headers.get('Content-Type'),
                        'http_status': response.status_code, 'sha256': sha(data)}
            if source['format'] == 'pdf' and not data.startswith(b'%PDF-'):
                raise ValueError(f'{path}: server did not return a PDF')
            path.write_bytes(data)
            record_path.write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
        data = path.read_bytes()
        info = json.loads(record_path.read_text())
        if info['sha256'] != sha(data):
            raise ValueError(f'{path}: snapshot hash mismatch')
        full_text, selections = extract(source, data)
        doc_path = documents / (source['id'] + '.txt')
        doc_path.write_text(full_text + '\n', encoding='utf-8', newline='\n')
        for selection, locator, text in selections:
            if len(text) < 40:
                raise ValueError(f"{source['id']}:{selection['key']}: suspiciously short excerpt")
            chunks.append({
                'id': source['id'] + ':' + selection['key'], 'source_id': source['id'],
                'title': source['title'], 'url': info['resolved_url'], 'locator': locator,
                'language': source['language'], 'jurisdiction': source['jurisdiction'],
                'topic': source['topic'], 'use': selection.get('use', 'general_retrieval'),
                'updated': source['updated'], 'next_review_due': source['next_review_due'],
                'accessed_on': info['accessed_on'], 'license': source['license'],
                'attribution': source.get('attribution', registry['licenses'][source['license']]['attribution']),
                'raw_sha256': info['sha256'], 'text_sha256': sha(text.encode()), 'text': text,
            })
        manifest.append({**source, **info, 'raw_path': path.relative_to(ROOT).as_posix(),
                         'document_path': doc_path.relative_to(ROOT).as_posix(),
                         'excerpt_count': len(selections), 'text_sha256': sha(full_text.encode())})
        print(f"{source['id']}: {len(selections)} excerpts")
    # Publish the index only after every selected source passes extraction checks.
    (ROOT / 'knowledge/chunks.jsonl').write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in chunks), encoding='utf-8', newline='\n')
    (ROOT / 'knowledge/manifest.json').write_text(json.dumps({
        'schema_version': 1, 'as_of': registry['as_of'], 'sources': manifest,
        'document_count': len(manifest), 'excerpt_count': len(chunks),
        'status': 'prepared_for_prototype; not clinically validated',
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(f'Prepared {len(manifest)} documents / {len(chunks)} excerpts; no model evaluation run.')


if __name__ == '__main__':
    main()
