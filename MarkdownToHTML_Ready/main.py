from pathlib import Path
from converter import convert_markdown

def main():
    print("=" * 40)
    print("          MARKDOWN TO HTML")
    print("=" * 40)
    print("Вставь Markdown-текст.")
    print("Для завершения ввода напиши END отдельной строкой.\n")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "END":
            break
        lines.append(line)

    markdown_text = "\n".join(lines)
    html_result = convert_markdown(markdown_text)

    output = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Markdown to HTML</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 850px; margin: 40px auto;
               padding: 0 20px; line-height: 1.6; color: #222; }
        pre { background: #f3f3f3; padding: 14px; overflow-x: auto; border-radius: 6px; }
        code { font-family: Consolas, monospace; }
        blockquote { border-left: 4px solid #aaa; margin-left: 0; padding-left: 16px; color: #555; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #bbb; padding: 8px; text-align: left; }
        img { max-width: 100%; }
    </style>
</head>
<body>
""" + html_result + """
</body>
</html>
"""

    output_path = Path(__file__).with_name("output.html")
    output_path.write_text(output, encoding="utf-8")

    print("\n========== HTML RESULT ==========\n")
    print(html_result)
    print(f"\nГотовый файл сохранён: {output_path}")
    print("\n================================")
    print("        CONVERSION COMPLETE")
    print("================================")

if __name__ == "__main__":
    main()
