#!/usr/bin/env python3
"""
Generate .h/.cpp/.c files from Eclipse CDT XML templates.

Usage:
  # C++ header
  python .claude/tools/template/gen_from_template.py \
      --type cpp_h \
      --output src/min_light_adder/min_light_adder.h \
      --namespace <项目根目录名> \
      --includes "<cstdint>|<vector>" \
      --declarations "...code..."

  # C source
  python .claude/tools/template/gen_from_template.py \
      --type c_c \
      --output src/mylib/mylib.c \
      --includes ""stdlib.h"|"string.h"" \
      --declarations "...code..."

Template types:
  cpp_h   → .claude/templates/cpp_h.xml
  cpp_cpp → .claude/templates/cpp_cpp.xml
  c_h     → .claude/templates/c_h.xml
  c_c     → .claude/templates/c_c.xml

Notes:
  - Multiple includes separated by '|' → one #include per line.
  - ${user} is auto-detected from system username.
  - include guard is auto-generated from output filename.
"""

import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path


# ── template type → XML file mapping ──
TEMPLATE_MAP = {
    'cpp_h':   'cpp_h.xml',
    'cpp_cpp': 'cpp_cpp.xml',
    'c_h':     'c_h.xml',
    'c_c':     'c_c.xml',
}

# ── templates directory (relative to script location) ──
# gen_from_template.py → template/ → tools/ → .claude/ → templates/
SCRIPT_DIR = Path(__file__).parent
TEMPLATES_DIR = SCRIPT_DIR.parent.parent / 'templates'


def get_username():
    """Detect system username."""
    return os.environ.get('USERNAME', os.environ.get('USER', 'unknown'))


def extract_content(xml_path):
    """Extract template body from Eclipse CDT XML file."""
    tree = ET.parse(xml_path)
    root = tree.getroot()
    template = root.find('.//template')
    if template is None or template.text is None:
        raise ValueError(f"No template content found in {xml_path}")
    content = template.text
    content = content.rstrip('\n\t ')
    if content.startswith('\n'):
        content = content[1:]
    return content


def make_include_guard(output_path):
    """Derive include-guard macro from output filename.  e.g. min_light_adder.h → MIN_LIGHT_ADDER_H_"""
    stem = Path(output_path).stem
    guard = stem.upper().replace('.', '_').replace('-', '_') + '_H_'
    return guard


def build_includes(includes_str):
    """Convert pipe-separated headers to #include lines."""
    if not includes_str:
        return ''
    parts = includes_str.split('|')
    lines = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if p.startswith('<'):
            lines.append(f'#include {p}')
        elif p.startswith('"'):
            lines.append(f'#include {p}')
        else:
            # bare header name → wrap in angle brackets
            lines.append(f'#include <{p}>')
    return '\n'.join(lines)


def generate(template_path, output_path, substitutions):
    """Generate a file from template with substitutions."""
    content = extract_content(template_path)

    # ── Handle ${currentDate:date('format')} ──
    def replace_date(match):
        fmt = match.group(1)
        java_to_py = {'yyyy': '%Y', 'yy': '%y', 'MM': '%m', 'dd': '%d',
                      'HH': '%H', 'mm': '%M', 'ss': '%S'}
        for j, p in java_to_py.items():
            fmt = fmt.replace(j, p)
        return datetime.now().strftime(fmt)

    content = re.sub(r"\$\{currentDate:date\('([^']+)'\)\}", replace_date, content)

    # ── Handle ${variable} substitutions ──
    for key, value in substitutions.items():
        content = content.replace('${' + key + '}', value)

    # Write
    out_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(out_dir, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"[OK] Generated: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Generate .h/.cpp/.c files from CDT XML templates'
    )
    parser.add_argument('--type', '-t', required=True, choices=list(TEMPLATE_MAP.keys()),
                        help='Template type')
    parser.add_argument('--output', '-o', required=True,
                        help='Output file path')
    parser.add_argument('--namespace', '-n', default='',
                        help='Namespace name — use the project root folder name (the folder containing .claude/)')
    parser.add_argument('--includes', '-i', default='',
                        help='Headers separated by | (e.g. "<cstdint>|<vector>")')
    parser.add_argument('--declarations', '-d', default='',
                        help='Declarations / implementation code')
    parser.add_argument('--author', '-a',
                        default=get_username(),
                        help='Author name (default: system username)')
    args = parser.parse_args()

    # Resolve template
    template_name = TEMPLATE_MAP[args.type]
    template_path = TEMPLATES_DIR / template_name

    if not template_path.exists():
        print(f"[Error] Template not found: {template_path}", file=sys.stderr)
        sys.exit(1)

    # Build substitutions
    file_name = os.path.basename(args.output)
    include_guard = make_include_guard(args.output)
    includes_block = build_includes(args.includes)

    if args.namespace:
        # Sanitize: replace hyphens and other C++-invalid chars with underscores
        safe_ns = args.namespace.replace('-', '_').replace('.', '_').replace(' ', '_')
        ns_begin = f'namespace {safe_ns} {{'
        ns_end = f'}} /* namespace {safe_ns} */'
    else:
        ns_begin = ''
        ns_end = ''

    substitutions = {
        'file_name':           file_name,
        'include_guard_symbol': include_guard,
        'user':                args.author,
        'includes':            includes_block,
        'namespace_begin':     ns_begin,
        'namespace_end':       ns_end,
        'declarations':        args.declarations,
    }

    generate(str(template_path), args.output, substitutions)


if __name__ == '__main__':
    main()
