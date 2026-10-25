"""Build the compact scrape extract the calculators read (compact_scrapes.jsonl).

Usage:
    python3 build_extract.py "<Question data>/Code-based scrapes" compact_scrapes.jsonl

It reads every code-based scrape (BEG3/, DBS2/, DIS4/ under the folder; the book is the
subfolder name) and writes one JSON line per problem case:

    {"book", "lessonId", "exe", "product", "pcn", "pcid", "file",
     "seeds": [{"seed", "parts": [{"desc", "q", "qd", "key", "choices", "tpl", "sol"}]}]}

q is the question string, qd the question description, desc the part description, key
the correct answer caption, sol the solution screens, all as plain text: one space
between tokens, a new line per block, " |" after each table cell, and a minus sign
written "-". The same problem case scraped twice is kept once (the file with more
versions wins)."""
import html
import json
import os
import re
import sys
from html.parser import HTMLParser

BLOCK = {'p', 'br', 'tr', 'li', 'h1', 'h2', 'h3', 'h4', 'ul', 'ol'}
CELL = {'td', 'th'}


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self.cur, self.keep = [], [], 0

    def flush(self):
        line = ' '.join(t for t in self.cur if t)
        line = re.sub(r'[ \t\u00a0\u2003\u2002\u2009]+', ' ', line).strip()
        if line:
            self.lines.append(line)
        self.cur = []

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get('class') or ''
        if tag == 'span' and 'qml_datatobecopied' in cls:
            self.keep += 1
            self.cur.append('')
        if tag in BLOCK and tag != 'tr' and not self.keep:
            self.flush()

    def handle_endtag(self, tag):
        if tag == 'span' and self.keep:
            self.keep -= 1
        if tag in CELL:
            self.cur.append('|')
        elif tag in BLOCK:
            self.flush()

    def handle_data(self, data):
        if self.keep:
            self.cur.append(data.strip().replace('\r\n', '\n'))
            return
        for tok in data.split():
            self.cur.append(tok)

    def text(self):
        self.flush()
        return '\n'.join(self.lines)


def plain(fragment, minus=True):
    """Plain text of an HTML fragment; minus=False keeps the minus sign as written
    (answer captions)."""
    if not fragment:
        return ''
    # popup tables are HTML inside <script type="text"><![CDATA[ ... ]]></script>
    fragment = re.sub(r'<script[^>]*>', '', fragment).replace('</script>', '').replace('<![CDATA[', '')
    if minus:
        fragment = fragment.replace('&#x2212;', '-').replace('−', '-')
    # MathML tokens are separate words: "x ‾ 1", "P ( X = 14 )"
    fragment = re.sub(r'</(mi|mn|mo|mtext|ms)>', r' </\1>', fragment)
    t = Text()
    t.feed(fragment)
    t.close()
    return t.text()


def solution(sol):
    return '\n'.join(plain(s.get('solutionHTML', '')) for s in (sol or {}).get('screens', []))


def part(p):
    return {'desc': plain(p.get('partDescription')), 'q': plain(p.get('questionString')),
            'qd': plain(p.get('questionDescription')), 'key': plain(p.get('correctCaption') or '', False) or
            plain(p.get('correctAnswerHTML') or '', False).replace('Correct Answer:', '').strip(),
            'choices': [plain(c.get('caption', '') if isinstance(c, dict) else str(c)) for c in p.get('distractors') or []],
            'tpl': p.get('answerTemplateURI'), 'sol': solution(p.get('solution'))}


def cases(path, book):
    d = json.load(open(path, encoding='utf-8'))
    for pc in d.get('pcns', []):
        seeds = [{'seed': s['seed'], 'parts': [part(p) for p in s.get('parts', [])]} for s in pc.get('seeds', [])]
        if not seeds:
            continue
        yield {'book': book, 'lessonId': d.get('lessonCMSID'), 'exe': pc.get('baseLessonEXE'),
               'product': pc.get('baseProduct'), 'pcn': pc.get('pcn'), 'pcid': str(pc.get('problemCaseID')),
               'file': os.path.basename(path), 'seeds': seeds}


def main(root, out):
    best = {}
    for book in sorted(os.listdir(root)):
        folder = os.path.join(root, book)
        if not os.path.isdir(folder) or book.startswith('_'):
            continue
        for dirpath, _, files in os.walk(folder):
            for f in sorted(files):
                if not f.endswith('.json'):
                    continue
                try:
                    for c in cases(os.path.join(dirpath, f), book):
                        k = (book, c['pcid'])
                        if k not in best or len(c['seeds']) > len(best[k]['seeds']):
                            best[k] = c
                except (ValueError, KeyError) as e:
                    print('skipped', f, e, file=sys.stderr)
    with open(out, 'w', encoding='utf-8') as fh:
        for c in best.values():
            fh.write(json.dumps(c, ensure_ascii=False) + '\n')
    print(len(best), 'problem cases written to', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
