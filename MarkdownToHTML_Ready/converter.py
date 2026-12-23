import html
import re


def inline_format(text):
    """Обрабатывает простые inline-конструкции Markdown."""
    text = html.escape(text, quote=False)

    # Сначала код, чтобы Markdown внутри `...` не форматировался.
    code_parts = []
    def save_code(match):
        code_parts.append("<code>" + match.group(1) + "</code>")
        return f"@@CODE{len(code_parts)-1}@@"
    text = re.sub(r"`([^`]+)`", save_code, text)

    # Изображения и ссылки
    text = re.sub(
        r"!\[([^\]]*)\]\((https?://[^\s)]+|[^)\s]+)\)",
        r'<img alt="\1" src="\2">',
        text
    )
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+|[^)\s]+)\)",
        r'<a href="\2">\1</a>',
        text
    )

    # Жирный, курсив и зачёркивание
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"__(.+?)__", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"(?<!_)_(?!_)(.+?)(?<!_)_(?!_)", r"<em>\1</em>", text)
    text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)

    for i, code_html in enumerate(code_parts):
        text = text.replace(f"@@CODE{i}@@", code_html)

    return text


def convert_markdown(markdown_text):
    """Преобразует распространённые элементы Markdown в HTML."""
    lines = markdown_text.splitlines()
    result = []
    paragraph = []
    list_type = None
    in_code = False
    code_lines = []
    in_table = False

    def flush_paragraph():
        if paragraph:
            result.append("<p>" + inline_format(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    def close_list():
        nonlocal list_type
        if list_type:
            result.append(f"</{list_type}>")
            list_type = None

    def is_table_row(line):
        return line.strip().startswith("|") and line.strip().endswith("|")

    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.strip()

        if line.startswith("```"):
            flush_paragraph()
            close_list()
            if not in_code:
                in_code = True
                code_lines = []
            else:
                result.append("<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>")
                in_code = False
            i += 1
            continue

        if in_code:
            code_lines.append(raw)
            i += 1
            continue

        if not line:
            flush_paragraph()
            close_list()
            i += 1
            continue

        # Таблица Markdown: строка заголовков, разделитель, строки данных.
        if is_table_row(line) and i + 1 < len(lines) and re.match(
            r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]
        ):
            flush_paragraph()
            close_list()
            headers = [c.strip() for c in line.strip("|").split("|")]
            result.append("<table><thead><tr>" +
                          "".join("<th>" + inline_format(c) + "</th>" for c in headers) +
                          "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and is_table_row(lines[i].strip()):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                result.append("<tr>" + "".join("<td>" + inline_format(c) + "</td>" for c in cells) + "</tr>")
                i += 1
            result.append("</tbody></table>")
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            flush_paragraph()
            close_list()
            level = len(heading.group(1))
            result.append(f"<h{level}>{inline_format(heading.group(2))}</h{level}>")
            i += 1
            continue

        if re.match(r"^([-*_])\s*\1\s*\1[\s*_ -]*$", line):
            flush_paragraph()
            close_list()
            result.append("<hr>")
            i += 1
            continue

        if line.startswith(">"):
            flush_paragraph()
            close_list()
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip()[1:].strip())
                i += 1
            result.append("<blockquote><p>" + inline_format(" ".join(quote_lines)) + "</p></blockquote>")
            continue

        unordered = re.match(r"^[-*+]\s+(.*)$", line)
        ordered = re.match(r"^\d+[.)]\s+(.*)$", line)
        if unordered or ordered:
            flush_paragraph()
            wanted = "ul" if unordered else "ol"
            if list_type != wanted:
                close_list()
                result.append(f"<{wanted}>")
                list_type = wanted
            item = unordered.group(1) if unordered else ordered.group(1)
            result.append("<li>" + inline_format(item) + "</li>")
            i += 1
            continue

        close_list()
        paragraph.append(line)
        i += 1

    flush_paragraph()
    close_list()

    if in_code:
        result.append("<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>")

    return "\n".join(result)
