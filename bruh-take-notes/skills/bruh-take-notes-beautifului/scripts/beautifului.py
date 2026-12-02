"""Discover Beautiful UI's official demos and gate shared ledger operations."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.request import urlopen

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL.parent / 'bruh-take-notes/scripts'))
from reference_search import search_report, save_report

BASE = 'https://www.beautifului.dev/'
ROUTES = {
    'waiting': ('等待、过程与完成', 'loading-state thinking-state streaming-text tool-chips task-rows'),
    'approval': ('提问、选择与确认', 'approval-card recommendation-card diff-table'),
    'compose': ('对话、输入与编辑', 'chat-composer prompt-bar selection-actions code-block'),
    'knowledge': ('检索、来源与洞察', 'search context-cards insight-cards'),
    'records': ('记录、筛选与批量改动', 'records-table filter-table diff-table'),
    'workspace': ('导航、流程与代理工作', 'sidebar-nav flowchart fine-tune-card agent-screen'),
}


class DemoParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = {}
        self.sections = set()
        self.anchor = None
        self.label = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'section' and attrs.get('id'):
            self.sections.add(attrs['id'])
        if tag == 'a' and attrs.get('href', '').startswith('#'):
            self.anchor = attrs['href'][1:]
            self.label = []

    def handle_data(self, data):
        if self.anchor is not None:
            self.label.append(data)

    def handle_endtag(self, tag):
        if tag == 'a' and self.anchor is not None:
            name = ' '.join(''.join(self.label).split())
            if name and self.anchor:
                self.links[self.anchor] = {'name': name, 'url': BASE + '#' + self.anchor}
            self.anchor = None


def catalog():
    with urlopen(BASE, timeout=15) as response:
        if response.geturl() != BASE:
            raise ValueError('官方目录发生跳转，请先核实新的来源。')
        parser = DemoParser()
        parser.feed(response.read(2_000_000).decode('utf-8'))
    items = {key: item for key, item in parser.links.items() if key in parser.sections}
    if not items:
        raise ValueError('未读到有对应 section 的官方导航，请在浏览器核实目录。')
    return items


def find_report(host, job, items):
    def terms(text):
        return set(re.findall(r'[a-z0-9]+', text.casefold()))
    host_words, job_words = terms(host), terms(job)
    ranked = []
    for key, item in items.items():
        label = terms(key + ' ' + item['name'])
        score = 4 * len(host_words & label) + len(job_words & label)
        for route, (_, members) in ROUTES.items():
            if route in host_words | job_words and key in members.split():
                score += 2
        if score:
            ranked.append((-score, key))
    ranked.sort()
    return search_report('beautifului', BASE, host, job, [items[k] for _, k in ranked[:6]], 'Public')


def check_sources(data, rows, items):
    policy = data.get('referencePolicy') or {}
    if policy.get('mode') != 'supplied' or not isinstance(policy.get('sources'), dict):
        raise ValueError('请用 referencePolicy.mode=supplied 登记 Beautiful UI 官方 demo。')
    notes = {n['id']: n for n in data.get('takeNotes', []) if isinstance(n, dict) and 'id' in n}
    for row in rows:
        note = notes.get((row.get('takeNote') or {}).get('id'), {})
        key = note.get('sourceId')
        item = items.get(key)
        if not item or note.get('source') != item['url'] or policy['sources'].get(key) != item['url']:
            raise ValueError(f"{row.get('id')}：需要当前官方目录的 sourceId 和完整 hash 网址。")


def run(args):
    if args.command == 'routes':
        for key, (label, _) in ROUTES.items():
            print(f'{key}\t{label}')
        return 0
    if args.command in ('brief', 'finish'):
        from ledger import load_ledger, run as ledger_run
        from ledger_intake import require_intake
        root = args.audit.resolve()
        ledger = load_ledger(root)
        data = ledger.data
        require_intake(data)
    items = catalog()
    if args.command == 'glance':
        print(f'Beautiful UI · {len(items)} demos · Built by Turbo Product design studio')
        keys = list(items)
    elif args.command == 'pick':
        if args.topic not in ROUTES:
            raise ValueError('未知任务，请运行 routes。')
        label, candidates = ROUTES[args.topic]
        print(label)
        keys = [key for key in candidates.split() if key in items]
    elif args.command == 'find':
        host, job = ' '.join(args.terms), getattr(args, 'job', '') or ''
        report = find_report(host, job, items)
        save_report(report, getattr(args, 'save', None))
        keys = [r['source'].split('#')[-1] for r in report['results']]
    else:
        rows = data.get('entries', [])
        if args.command == 'brief':
            selected = set(args.entries)
            rows = [row for row in rows if row.get('id') in selected]
            if {row.get('id') for row in rows} != selected:
                raise ValueError('brief 包含未知条目。')
        else:
            rows = [row for row in rows if row.get('status') in ('accepted', 'implemented', 'keep')]
        from ledger_fit import provider_studies
        candidates = provider_studies(ledger, rows, 'beautifului', lambda host, job: find_report(host, job, items),
                                      finishing=args.command == 'finish')
        extra = [{'id': c['source'], 'takeNote': {'id': c.get('note')}} for c in candidates]
        check_sources(data, [*rows, *extra], items)
        if args.command == 'finish':
            return ledger_run('finish', root, verified_provider='beautifului')
        for row in rows:
            result = ledger_run('brief', root, key=row['id'], verified_provider='beautifului')
            if result:
                return result
        return 0
    for key in keys:
        print(f"{key}\t{items[key]['name']}\t{items[key]['url']}")
    if not keys:
        print('没有匹配 demo。换词或回 glance 看完整目录。')
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('routes', 'glance', 'pick', 'find', 'brief', 'finish'):
        sub = commands.add_parser(name)
        if name == 'pick':
            sub.add_argument('topic')
        elif name == 'find':
            sub.add_argument('terms', nargs='+')
            sub.add_argument('--job')
            sub.add_argument('--save', type=Path)
        elif name in ('brief', 'finish'):
            sub.add_argument('audit', type=Path)
            if name == 'brief':
                sub.add_argument('entries', nargs='+')
    try:
        return run(parser.parse_args())
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
