#!/usr/bin/env python3
"""Export local Markdown and vector figures to PDF; see README.md in this folder."""

import argparse
from html import escape
from io import BytesIO
import json
import os
from pathlib import Path
import sys
import tempfile
from urllib.parse import quote, unquote, urlsplit, urlunsplit, urljoin
import xml.etree.ElementTree as ET

import markdown
from revision import get_revision, load_revision
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, HRFlowable, Image, ListFlowable,
    ListItem, NextPageTemplate, PageBreak, PageTemplate, Paragraph,
    Preformatted, Spacer, Table, TableStyle,
)


MARGIN = 42
INK = colors.HexColor('#182D40')
MUTED = colors.HexColor('#536575')


def read_markdown(path):
    html = markdown.markdown(
        path.read_text(encoding='utf-8'),
        extensions=['tables', 'fenced_code', 'sane_lists'],
        output_format='xhtml',
    )
    return ET.fromstring('<document>' + html + '</document>')


def local_path(url, source):
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        raise ValueError(f'Images must be local files: {url}')
    return (source.parent / unquote(parts.path)).resolve()


def relative_link(url, source, output, source_base_url=None):
    parts = urlsplit(url)
    if parts.scheme or parts.netloc or not parts.path:
        return url
    if source_base_url:
        relative = urlunsplit(('', '', quote(unquote(parts.path), safe='/'), parts.query, parts.fragment))
        return urljoin(source_base_url.rstrip('/') + '/', relative)
    target = (source.parent / unquote(parts.path)).resolve()
    path = quote(os.path.relpath(target, output.parent), safe='/:')
    return urlunsplit(('', '', path, parts.query, parts.fragment))


def inline(node, source, output, source_base_url=None):
    """Convert parsed inline markup to ReportLab's small HTML subset."""
    result = escape(node.text or '')
    for child in node:
        inner = inline(child, source, output, source_base_url)
        if child.tag in {'strong', 'b'}:
            result += f'<b>{inner}</b>'
        elif child.tag in {'em', 'i'}:
            result += f'<i>{inner}</i>'
        elif child.tag == 'code':
            result += f'<font name="Courier">{inner}</font>'
        elif child.tag == 'a':
            href = escape(relative_link(child.get('href', ''), source, output, source_base_url), quote=True)
            result += f'<link href="{href}" color="#294A69"><u>{inner}</u></link>'
        elif child.tag == 'br':
            result += '<br/>'
        else:
            raise ValueError(f'Unsupported inline Markdown/HTML element: {child.tag}')
        result += escape(child.tail or '')
    return result


def styles(font_dir):
    fonts = ['LiberationSans-Regular.ttf', 'LiberationSans-Bold.ttf', 'LiberationSans-Italic.ttf']
    if font_dir and all((font_dir / name).is_file() for name in fonts):
        for name, filename in zip(['Body', 'Body-Bold', 'Body-Italic'], fonts):
            pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
        pdfmetrics.registerFontFamily(
            'Body', normal='Body', bold='Body-Bold', italic='Body-Italic', boldItalic='Body-Bold'
        )
        normal, bold = 'Body', 'Body-Bold'
    else:
        normal, bold = 'Helvetica', 'Helvetica-Bold'
    return {
        'body': ParagraphStyle('body', fontName=normal, fontSize=10.5, leading=14, textColor=INK, spaceAfter=5),
        'revision': ParagraphStyle('revision', fontName=normal, fontSize=9, leading=12, textColor=MUTED, spaceAfter=8),
        'title': ParagraphStyle('title', fontName=bold, fontSize=21, leading=25, textColor=INK, spaceAfter=11, keepWithNext=True),
        'h2': ParagraphStyle('h2', fontName=bold, fontSize=12.8, leading=16, textColor=INK, spaceBefore=10, spaceAfter=6, keepWithNext=True),
        'h3': ParagraphStyle('h3', fontName=bold, fontSize=11.5, leading=14, textColor=INK, spaceBefore=8, spaceAfter=4, keepWithNext=True),
        'h4': ParagraphStyle('h4', fontName=bold, fontSize=10.5, leading=13, textColor=INK, spaceBefore=5, spaceAfter=3, keepWithNext=True),
        'story': ParagraphStyle('story', fontName=normal, fontSize=10.5, leading=14, textColor=INK, leftIndent=10, spaceAfter=6),
        'cell': ParagraphStyle('cell', fontName=normal, fontSize=10, leading=12.5, textColor=INK),
        'code': ParagraphStyle('code', fontName='Courier', fontSize=9, leading=12, spaceAfter=8),
    }


class VectorFigure(Flowable):
    def __init__(self, path, max_width, max_height, placements):
        super().__init__()
        self.path = path
        self.placements = placements
        page = PdfReader(path).pages[0]
        width, height = float(page.mediabox.width), float(page.mediabox.height)
        self.scale = min(max_width / width, max_height / height)
        self.width, self.height = width * self.scale, height * self.scale
        self.hAlign = 'CENTER'

    def draw(self):
        x, y = self.canv.absolutePosition(0, 0)
        self.placements.append((self.canv.getPageNumber() - 1, self.path, self.scale, x, y))


def export(args, root):
    source, output = args.input.resolve(), args.output.resolve()
    if source == output:
        raise ValueError('The output must differ from the Markdown input.')
    config = json.loads(args.layout.read_text(encoding='utf-8')) if args.layout else {}
    allowed = {'page_break_before', 'landscape_before', 'portrait_before', 'repeat_heading'}
    if not isinstance(config, dict):
        raise ValueError('Layout JSON must be an object.')
    if set(config) - allowed:
        raise ValueError(f"Unknown layout settings: {', '.join(sorted(set(config) - allowed))}")
    for key in allowed - {'repeat_heading'}:
        if key in config and (not isinstance(config[key], list) or not all(isinstance(x, str) and x for x in config[key])):
            raise ValueError(f'{key} must be a list of nonempty text prefixes.')
    if 'repeat_heading' in config and not isinstance(config['repeat_heading'], bool):
        raise ValueError('repeat_heading must be a boolean.')
    figures = {}
    for mapping in args.figure:
        image, separator, pdf = mapping.partition('=')
        if not separator:
            raise ValueError('--figure requires IMAGE=PDF')
        figures[Path(image).resolve()] = Path(pdf).resolve()

    style = styles(args.font_dir)
    title_node = root.find('h1')
    title = args.title or (''.join(title_node.itertext()) if title_node is not None else source.stem)
    revision = load_revision(args.revision_file) if args.revision_file else get_revision(source)
    footer = revision['label'] + ' | ' + title
    base = BytesIO()

    def decorate(canvas, doc):
        width, _ = canvas._pagesize
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor('#D7E0E6'))
        canvas.setLineWidth(.5)
        canvas.line(MARGIN, 32, width - MARGIN, 32)
        canvas.setFont(style['body'].fontName, 8)
        canvas.setFillColor(MUTED)
        label = footer
        while pdfmetrics.stringWidth(label, style['body'].fontName, 8) > width - 2 * MARGIN - 30:
            label = label[:-4] + '...'
        canvas.drawString(MARGIN, 20, label)
        canvas.drawRightString(width - MARGIN, 20, str(doc.page))
        canvas.restoreState()

    doc = BaseDocTemplate(base, pagesize=A4, title=title, author='', allowSplitting=1)
    for name, size in [('portrait', A4), ('landscape', landscape(A4))]:
        width, height = size
        frame = Frame(MARGIN, 43, width - 2 * MARGIN, height - 79,
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        doc.addPageTemplates(PageTemplate(name, frames=[frame], onPage=decorate, pagesize=size))

    story = [Paragraph(escape('Revision: ' + revision['label']), style['revision'])]
    placements, used_rules = [], set()
    orientation = 'portrait'
    last_heading = None

    def new_page(target, repeat=False):
        nonlocal orientation
        orientation = target
        if story:
            story.extend([NextPageTemplate(target), PageBreak()])
        elif target != 'portrait':
            doc._firstPageTemplateIndex = 1
        if repeat and last_heading is not None:
            story.append(Paragraph(inline(last_heading, source, output, args.source_base_url), style['h2']))

    def render(node, quoted=False):
        nonlocal last_heading
        images = list(node.iter('img'))
        text = ''.join(node.itertext()).strip()
        if images:
            if node.tag != 'p' or len(node) != 1 or node[0].tag != 'img' or text:
                raise ValueError('Place each image in its own Markdown paragraph.')
            text = images[0].get('alt', '')
        target, matched_rule = orientation, False
        for rule in ['page_break_before', 'landscape_before', 'portrait_before']:
            for prefix in config.get(rule, []):
                key = (rule, prefix)
                if key not in used_rules and text.startswith(prefix):
                    used_rules.add(key)
                    matched_rule = True
                    if rule == 'landscape_before':
                        target = 'landscape'
                    elif rule == 'portrait_before':
                        target = 'portrait'
        if matched_rule:
            new_page(target, repeat=config.get('repeat_heading', False) and node.tag not in {'h1', 'h2', 'h3'})
        if images:
            path = local_path(images[0].get('src', ''), source)
            if path.suffix.lower() in {'.svg', '.pdf'}:
                vector = figures.get(path, path if path.suffix.lower() == '.pdf' else None)
                if vector is None:
                    raise ValueError(f'No vector PDF supplied for {path}; use --figure IMAGE=PDF or export.sh.')
                page = PdfReader(vector).pages[0]
                if float(page.mediabox.width) / float(page.mediabox.height) > 1.3 and orientation != 'landscape':
                    new_page('landscape', repeat=config.get('repeat_heading', False))
                width = (landscape(A4) if orientation == 'landscape' else A4)[0] - 2 * MARGIN
                story.append(VectorFigure(vector, width, 445 if orientation == 'landscape' else 620, placements))
            else:
                image = Image(str(path))
                width = (landscape(A4) if orientation == 'landscape' else A4)[0] - 2 * MARGIN
                scale = min(width / image.imageWidth, (445 if orientation == 'landscape' else 620) / image.imageHeight)
                image.drawWidth, image.drawHeight = image.imageWidth * scale, image.imageHeight * scale
                story.append(image)
            story.append(Spacer(1, 12))
        elif node.tag in {'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}:
            if node.tag == 'h2':
                last_heading = node
            key = 'title' if node.tag == 'h1' else (node.tag if node.tag in style else 'h4')
            story.append(Paragraph(inline(node, source, output, args.source_base_url), style[key]))
        elif node.tag == 'p':
            key = 'story' if quoted else 'body'
            story.append(Paragraph(inline(node, source, output, args.source_base_url), style[key]))
        elif node.tag == 'blockquote':
            for child in node:
                render(child, quoted=True)
        elif node.tag == 'table':
            rows = []
            for row in node.iter('tr'):
                cells = []
                for cell in row:
                    value = inline(cell, source, output, args.source_base_url)
                    cells.append(Paragraph(f'<b>{value}</b>' if cell.tag == 'th' else value, style['cell']))
                rows.append(cells)
            width = (landscape(A4) if orientation == 'landscape' else A4)[0] - 2 * MARGIN
            cols = len(rows[0])
            widths = [156, width - 156] if cols == 2 else [width / cols] * cols
            table = Table(rows, colWidths=widths, repeatRows=1, hAlign='LEFT')
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8EFF4')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F6F8FA'), colors.white]),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('LINEBELOW', (0, -1), (-1, -1), .5, colors.HexColor('#D7E0E6')),
            ]))
            story.extend([table, Spacer(1, 7)])
        elif node.tag in {'ul', 'ol'}:
            items = []
            for child in node:
                if any(n.tag in {'ul', 'ol'} for n in child):
                    raise ValueError('Nested lists are not supported by this exporter.')
                paragraphs = list(child) if child.find('p') is not None else [child]
                items.append(ListItem([Paragraph(inline(p, source, output, args.source_base_url), style['body']) for p in paragraphs]))
            story.append(ListFlowable(items, bulletType='1' if node.tag == 'ol' else 'bullet', leftIndent=16, bulletFontSize=8))
        elif node.tag == 'pre':
            story.append(Preformatted(''.join(node.itertext()).rstrip(), style['code']))
        elif node.tag == 'hr':
            story.append(HRFlowable(width='100%', color=colors.HexColor('#D7E0E6'), spaceBefore=8, spaceAfter=8))
        else:
            raise ValueError(f'Unsupported block Markdown/HTML element: {node.tag}')

    for node in root:
        render(node)
    doc.build(story)
    reader = PdfReader(base)
    for index, path, scale, x, y in placements:
        page = PdfReader(path).pages[0]
        reader.pages[index].merge_transformed_page(page, Transformation().scale(scale).translate(x, y))
    writer = PdfWriter()
    writer.append(reader)
    writer.add_metadata({
        '/Title': title, '/Subject': revision['label'],
        '/SourceCommit': revision['commit'] or '',
        '/SourceDate': revision['commit_timestamp'] or '',
        '/WorkingCopy': str(revision['dirty']).lower(),
    })
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, prefix='.export-', suffix='.pdf', delete=False) as stream:
            temporary = Path(stream.name)
            writer.write(stream)
        temporary.replace(output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f'Exported: {output} ({len(reader.pages)} pages)')


def default_font_dir():
    candidates = [
        Path('/usr/share/fonts/liberation-sans-fonts'),
        Path('/usr/share/fonts/truetype/liberation'),
        Path('/usr/share/fonts/truetype/liberation2'),
    ]
    return next((p for p in candidates if (p / 'LiberationSans-Regular.ttf').is_file()), None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Markdown source; image/link paths are relative to this file')
    parser.add_argument('--output', type=Path, help='Destination PDF')
    parser.add_argument('--figure', action='append', default=[], metavar='IMAGE=PDF', help='Map an SVG image to a preconverted vector PDF (repeatable)')
    parser.add_argument('--layout', type=Path, help='Optional JSON page-layout rules')
    parser.add_argument('--title', help='Override PDF title; otherwise use the first Markdown H1')
    parser.add_argument('--revision-file', type=Path, help='Frozen revision JSON; otherwise infer from Git')
    parser.add_argument('--source-base-url', help='Repository URL for the Markdown directory, to make PDF source links portable')
    parser.add_argument('--font-dir', type=Path, default=default_font_dir(), help='Directory of Liberation Sans TTFs; falls back to Helvetica')
    parser.add_argument('--list-images', action='store_true', help='List referenced local image paths without exporting')
    parser.add_argument('--null', action='store_true', help='NUL-delimit --list-images output for shell use')
    args = parser.parse_args()
    try:
        root = read_markdown(args.input)
        if args.list_images:
            paths = dict.fromkeys(local_path(n.get('src', ''), args.input.resolve()) for n in root.iter('img'))
            for path in paths:
                sys.stdout.write(str(path) + ('\0' if args.null else '\n'))
        else:
            if args.output is None:
                parser.error('--output is required unless --list-images is used')
            export(args, root)
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(1, f'export.py: {error}\n')


if __name__ == '__main__':
    main()
