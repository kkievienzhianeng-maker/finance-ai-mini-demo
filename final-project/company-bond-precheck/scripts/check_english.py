"""Check maintained source filenames and text for CJK characters before packaging."""
import argparse
import json
from pathlib import Path

TEXT = {'.py', '.md', '.txt', '.json', '.csv', '.html', '.yml', '.yaml', '.toml', '.ini', '.cfg'}


def has_cjk(text):
    return any(0x3400 <= ord(c) <= 0x9fff or 0xf900 <= ord(c) <= 0xfaff for c in text)


def check(root):
    violations = []
    for path in Path(root).rglob('*'):
        if '.git' in path.parts or '__pycache__' in path.parts:
            continue
        relative = str(path.relative_to(root))
        if has_cjk(relative):
            violations.append({'file': relative, 'issue': 'CJK filename'})
        if path.is_file() and (path.suffix.lower() in TEXT or path.name in ('.gitignore', 'LICENSE')):
            content = path.read_text(encoding='utf-8-sig', errors='strict')
            for line_number, line in enumerate(content.splitlines(), 1):
                if has_cjk(line):
                    violations.append({'file': relative, 'line': line_number, 'issue': 'CJK text'})
    return {'all_pass': not violations, 'violations': violations,
            'scope': 'Maintained text and filenames; not OCR or a test of English writing quality.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args()
    result = check(Path(args.root))
    print(json.dumps(result, indent=2))
    if not result['all_pass']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
