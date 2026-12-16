import argparse
import json
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

parser = argparse.ArgumentParser()
parser.add_argument('smali_dir', nargs='?', default=os.path.join('apk_decoded', 'smali'))
parser.add_argument('--dict', default=os.path.join(SCRIPT_DIR, 'zh_dict.json'))
parser.add_argument('--prefix', default=os.path.join(SCRIPT_DIR, 'zh_prefix.json'))
parser.add_argument('--report', default='translation_report.txt')
args = parser.parse_args()

with open(args.dict, encoding='utf-8') as f:
    D = json.load(f)
with open(args.prefix, encoding='utf-8') as f:
    P = json.load(f)

PREFIX_ITEMS = sorted(P.items(), key=lambda kv: -len(kv[0]))


def unescape(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\\' and i + 1 < n:
            d = s[i + 1]
            if d == 'n':
                out.append('\n'); i += 2
            elif d == 't':
                out.append('\t'); i += 2
            elif d == 'r':
                out.append('\r'); i += 2
            elif d == '"':
                out.append('"'); i += 2
            elif d == "'":
                out.append("'"); i += 2
            elif d == '\\':
                out.append('\\'); i += 2
            elif d == 'u':
                out.append(chr(int(s[i + 2:i + 6], 16))); i += 6
            elif d == 'b':
                out.append('\b'); i += 2
            elif d == 'f':
                out.append('\f'); i += 2
            else:
                out.append(d); i += 2
        else:
            out.append(c); i += 1
    return ''.join(out)


def escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == '\\':
            out.append('\\\\')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\r':
            out.append('\\r')
        elif o < 0x20 or o > 0x7e:
            out.append('\\u%04x' % o)
        else:
            out.append(ch)
    return ''.join(out)


PAT = re.compile(r'(?m)^([ \t]*const-string(?:/jumbo)?[ \t]+[vp][0-9]+,[ \t]*)"((?:[^"\\]|\\.)*)"([ \t\r]*)$')

found = {}
unmatched_count = 0
files_changed = 0
total_repl = 0


def lookup(val):
    if val in D:
        return D[val]
    if len(val) >= 40:
        for pre, zh in PREFIX_ITEMS:
            if val.startswith(pre):
                return zh
    return None


def repl(m):
    global total_repl, unmatched_count
    raw = m.group(2)
    val = unescape(raw)
    zh = lookup(val)
    if zh is None:
        unmatched_count += 1
        return m.group(0)
    found[val] = zh
    total_repl += 1
    return m.group(1) + '"' + escape(zh) + '"' + m.group(3)


for root, dirs, files in os.walk(args.smali_dir):
    for fn in files:
        if not fn.endswith('.smali'):
            continue
        path = os.path.join(root, fn)
        with open(path, encoding='utf-8') as f:
            text = f.read()
        if 'const-string' not in text:
            continue
        new = PAT.sub(repl, text)
        if new != text:
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(new)
            files_changed += 1

print('smali 文件被修改:', files_changed)
print('替换的字符串指令数:', total_repl)
print('命中的不同词条数:', len(found))

missing = [k for k in D if k not in found]
print('词典中未在 smali 命中的条目数:', len(missing))
with open(args.report, 'w', encoding='utf-8') as f:
    f.write('未命中词条:\n')
    for k in missing:
        f.write('  ' + repr(k) + '\n')
