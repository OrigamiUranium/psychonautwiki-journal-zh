import argparse
import json
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

parser = argparse.ArgumentParser()
parser.add_argument('smali_dir', nargs='?', default=os.path.join('apk_decoded', 'smali'))
parser.add_argument('--dict', default=os.path.join(SCRIPT_DIR, 'zh_dict.json'))
parser.add_argument('--prefix', default=os.path.join(SCRIPT_DIR, 'zh_prefix.json'))
args = parser.parse_args()

pat = re.compile(r'^[ \t]*const-string(?:/jumbo)?[ \t]+[vp][0-9]+,[ \t]*"((?:[^"\\]|\\.)*)"[ \t\r]*$')
esc = re.compile(r'\\u([0-9a-fA-F]{4})')


def unescape(s):
    return esc.sub(lambda m: chr(int(m.group(1), 16)), s.replace('\\n', '\n').replace('\\t', '\t'))


def has_cjk(s):
    return any('\u4e00' <= c <= '\u9fff' for c in s)


files = 0
instr = 0
distinct = set()
for root, d, fs in os.walk(args.smali_dir):
    for fn in fs:
        if not fn.endswith('.smali'):
            continue
        p = os.path.join(root, fn)
        hit = 0
        for line in open(p, encoding='utf-8'):
            m = pat.match(line.rstrip('\n'))
            if not m:
                continue
            v = unescape(m.group(1))
            if has_cjk(v):
                hit += 1
                instr += 1
                distinct.add(v)
        if hit:
            files += 1
print('含中文的 smali 文件:', files)
print('中文 const-string 指令数:', instr)
print('不同中文串数:', len(distinct))

D = json.load(open(args.dict, encoding='utf-8'))
P = json.load(open(args.prefix, encoding='utf-8'))
print('精确词典条目:', len(D))
print('长段落前缀词典条目:', len(P))
