#!/usr/bin/env python3
"""Import explicitly selected chapters from a private English Markdown master.

Uses the Python standard library. Run with --check to validate without writing.
The master and the Korean reference should stay outside the public repository.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re


class ImportError(ValueError):
    pass


class Inline(HTMLParser):
    tags = {'em': ('<em>', '</em>'), 'gray-text': ('<span class="gray-text">', '</span>')}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.output = []
        self.text = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.tags or attrs:
            raise ImportError(f'Unsupported source tag or attributes: {tag}')
        self.stack.append(tag)
        self.output.append(self.tags[tag][0])

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            raise ImportError(f'Unbalanced source markup: {tag}')
        self.output.append(self.tags[tag][1])

    def handle_data(self, data):
        self.text.append(data)
        # Entity-escape braces so prose cannot be interpreted as Liquid.
        self.output.append(html.escape(data).replace('{', '&#123;'))

    def handle_comment(self, data):
        raise ImportError('Unexpected HTML comment in prose')

    def finish(self, raw):
        self.feed(raw)
        self.close()
        if self.stack:
            raise ImportError('Unclosed source markup')
        return ''.join(self.output), ''.join(self.text)


@dataclass
class Unit:
    number: int
    kind: str
    raw: str
    sender: str = ''
    unread: str = ''


def parse_chapter(body):
    sections = [[]]
    expected = []
    sender = ''
    pending_label = False
    in_group = False
    for block in re.split(r'\n\s*\n', body.strip()):
        block = block.strip()
        if not block:
            continue
        if re.fullmatch(r'/\*-Volume [12]-\*/', block):
            continue
        if block in ('/*-group chat beginning-*/', '/*-group chat end-*/'):
            in_group = block.endswith('beginning-*/')
            continue
        if block == '✻ ✻ ✻':
            if pending_label or not sections[-1]:
                raise ImportError('Scene boundary beside an incomplete message or empty section')
            sections.append([])
            continue
        draft = re.fullmatch(r'\[\.\.\.\]\{(.*)\}', block, re.S)
        if draft:
            if pending_label:
                raise ImportError('Incoming sender label followed by an unsent draft')
            _, text = Inline().finish(draft[1])
            expected.append(text)
            sections[-1].append(Unit(len(expected), 'draft', draft[1]))
            continue
        label = re.fullmatch(r'[→↓]\[(.+)\]', block)
        if label:
            if pending_label:
                raise ImportError('Sender label without a following message')
            sender = label[1]
            pending_label = True
            continue
        match = re.fullmatch(r'([→←↓])?\{(.*)\}', block, re.S)
        if match:
            arrow, raw = match.groups()
            if arrow != '←' and not sender:
                raise ImportError('Incoming message without an established sender')
            rendered, text = Inline().finish(raw)
            kind = {'←': 'outgoing', '↓': 'notification'}.get(arrow, 'incoming')
            unread = ''
            # The initial Haemin group message has a missing incoming arrow.
            # Elsewhere, extract terminal counts only inside marked group chats.
            if kind != 'notification' and (in_group or arrow is None):
                count = re.fullmatch(r'(.*) ([1-9][0-9]*)', raw, re.S)
                if count:
                    raw, unread = count.groups()
            expected.append(text)
            sections[-1].append(Unit(len(expected), kind, raw, sender if kind != 'outgoing' else '', unread))
            pending_label = False
            continue
        if pending_label:
            raise ImportError('Sender label followed by prose instead of a message')
        if block.startswith(('→', '←', '↓', '[...]', '/*')):
            raise ImportError('Unrecognized message or editorial marker')
        memo = re.fullmatch(r'<memo>(.*?)</memo>', block, re.S)
        raw = memo[1] if memo else block
        _, text = Inline().finish(raw)
        expected.append(text)
        sections[-1].append(Unit(len(expected), 'memo' if memo else 'paragraph', raw))
    if pending_label or in_group or not sections[-1]:
        raise ImportError('Incomplete message, group-chat block, or final section')
    return sections, expected


def render_section(units):
    output = []
    chat = []
    notifications = []

    def flush_chat():
        if not chat:
            return
        rows = []
        previous = None
        for unit in chat:
            key = unit.kind, unit.sender
            first = key != previous
            label = (f'<div class="message-sender" data-source-metadata="true">{html.escape(unit.sender)}</div>'
                     if unit.kind == 'incoming' and first else '')
            accessible = f'Received from {unit.sender}' if unit.kind == 'incoming' else 'Sent message'
            count = (f' <span class="unread" aria-label="{unit.unread} unread recipient">{unit.unread}</span>'
                     if unit.unread else '')
            message, _ = Inline().finish(unit.raw)
            rows.append(
                f'<div class="message-row {unit.kind} {"new-sender" if first else "continuation"}" '
                f'data-source-unit="{unit.number}" data-sender="{html.escape(unit.sender)}" '
                f'role="group" aria-label="{html.escape(accessible)}">'
                f'<div class="message-body">{label}<div class="message-bubble">{message}</div></div>{count}</div>'
            )
            previous = key
        output.append('<div class="chat-log" role="group" aria-label="Text messages">' + ''.join(rows) + '</div>')
        chat.clear()

    def flush_notifications():
        if notifications:
            output.append('<div class="notification-stack">' + ''.join(notifications) + '</div>')
            notifications.clear()

    for unit in units:
        if unit.kind in ('incoming', 'outgoing'):
            flush_notifications()
            chat.append(unit)
            continue
        flush_chat()
        content, _ = Inline().finish(unit.raw)
        if unit.kind == 'notification':
            notifications.append(
                f'<div class="notification-card" data-source-unit="{unit.number}" '
                f'data-sender="{html.escape(unit.sender)}" role="group" '
                f'aria-label="Message notification from {html.escape(unit.sender)}">'
                '<div class="notification-type" data-source-metadata="true">'
                '<span class="notification-icon" aria-hidden="true"></span><span>Message preview</span></div>'
                f'<div class="notification-sender" data-source-metadata="true">{html.escape(unit.sender)}</div>'
                f'<p class="notification-text">{content}</p></div>'
            )
            continue
        flush_notifications()
        if unit.kind == 'draft':
            output.append(
                f'<div class="draft-message" data-source-unit="{unit.number}" '
                'role="group" aria-label="Unsent draft message">'
                '<div class="draft-message-label" data-source-metadata="true">Draft</div>'
                f'<div class="draft-message-field"><span>{content}</span>'
                '<span class="draft-message-caret" aria-hidden="true"></span></div></div>'
            )
        elif unit.kind == 'memo':
            output.append(f'<div class="sticky-note" data-source-unit="{unit.number}"><p>{content}</p></div>')
        else:
            output.append(f'<p data-source-unit="{unit.number}">{content}</p>')
    flush_chat()
    flush_notifications()
    return '\n'.join(output) + '\n'


class ExtractUnits(HTMLParser):
    """Independently read visible source text back from the generated HTML."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.units = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'data-source-unit' in attrs:
            number = int(attrs['data-source-unit'])
            if self.current is not None or number in self.units:
                raise ImportError('Nested or duplicate source unit')
            self.current = number
            self.units[number] = []
        self.stack.append((tag, attrs))

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1][0] != tag:
            raise ImportError(f'Invalid generated HTML: closing {tag}')
        _, attrs = self.stack.pop()
        if 'data-source-unit' in attrs:
            self.current = None

    def handle_data(self, data):
        if self.current is not None and not any(a.get('data-source-metadata') for _, a in self.stack):
            self.units[self.current].append(data)


def verify_rendered(rendered, expected):
    parser = ExtractUnits()
    parser.feed(''.join(rendered))
    parser.close()
    actual = [''.join(value) for _, value in sorted(parser.units.items())]
    if parser.stack or actual != expected:
        raise ImportError('Generated text differs from the English master')


def plan_import(source, catalog, selected, preview=False):
    headings = list(re.finditer(r'^<chapter>(\d+)\. (.*?)</chapter>[ \t]*$', source, re.M))
    if [int(h[1]) for h in headings] != [c['number'] for c in catalog['chapters']]:
        raise ImportError('Missing, duplicate, or reordered chapter headings')
    result = {}
    stats = []
    for index, heading in enumerate(headings):
        number = int(heading[1])
        entry = catalog['chapters'][index]
        if heading[2] != entry['title']:
            raise ImportError(f'Chapter {number} title differs from the catalog')
        if number not in selected:
            continue
        end = headings[index+1].start() if index+1 < len(headings) else len(source)
        sections, expected = parse_chapter(source[heading.end():end])
        if len(sections) != entry['sections']:
            raise ImportError(f'Chapter {number} scene boundaries differ from the catalog')
        rendered = [render_section(units) for units in sections]
        verify_rendered(rendered, expected)
        folder = Path('EDIT_CHAPTERS_HERE') / f'chapter_{number:02d}'
        metadata = dict(layout='chapter', chapter_number=number, title=entry['title'], korean_title=entry['korean_title'], volume=entry['volume'])
        if preview:
            metadata.update(preview=True, sitemap=False)
        front = '---\n' + ''.join(f'{key}: {json.dumps(value, ensure_ascii=False)}\n' for key, value in metadata.items()) + '---\n'
        result[folder/'front_matter.yml'] = front
        for section_number, body in enumerate(rendered, 1):
            result[folder/f'section_{section_number:02d}.html'] = body
        kinds = {}
        for units in sections:
            for unit in units:
                kinds[unit.kind] = kinds.get(unit.kind, 0) + 1
        stats.append(dict(chapter=number, sections=len(sections), source_units=len(expected), kinds=kinds, text_preserved=True))
    return result, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master', type=Path, help='Private full English Markdown file')
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--chapters', type=int, nargs='+')
    selection.add_argument('--all', action='store_true')
    parser.add_argument('--check', action='store_true', help='Validate without writing files')
    parser.add_argument('--preview', action='store_true', help='Mark imported chapters as previews and omit from sitemap')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    catalog = json.loads((root/'_data/novel.json').read_text(encoding='utf-8'))
    available = {entry['number'] for entry in catalog['chapters']}
    selected = available if args.all else set(args.chapters)
    if not selected or not selected <= available:
        parser.error('Select chapter numbers from 0 through 8')
    try:
        outputs, stats = plan_import(args.master.read_text(encoding='utf-8'), catalog, selected, args.preview)
    except (ImportError, OSError) as error:
        parser.exit(1, f'Import stopped: {error}. No files written.\n')
    if not args.check:
        # Validate everything before touching the derived content.
        for path, body in outputs.items():
            destination = root/path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(body, encoding='utf-8')
        for number in selected:
            folder = Path('EDIT_CHAPTERS_HERE')/f'chapter_{number:02d}'
            for old in (root/folder).glob('section_*.html'):
                if old.relative_to(root) not in outputs:
                    old.unlink()
    print(json.dumps(dict(check_only=args.check, chapters=stats), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
