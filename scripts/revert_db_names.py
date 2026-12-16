import argparse
import os

parser = argparse.ArgumentParser()
parser.add_argument('smali_dir', nargs='?', default=os.path.join('apk_decoded', 'smali'))
args = parser.parse_args()

UI = r'\u4f53\u9a8c'
IN = r'\u6444\u5165'

FIX = [
    (r'A\F.smali', 720, UI, 'Experience'),
    (r'A\F.smali', 1055, IN, 'Ingestion'),
    (r'com\isaakhanimann\journal\data\room\AppDatabase_Impl.smali', 40, UI, 'Experience'),
    (r'com\isaakhanimann\journal\data\room\AppDatabase_Impl.smali', 42, IN, 'Ingestion'),
    (r'm2.1\s.smali', 100, IN, 'Ingestion'),
    (r'x2.1\B.smali', 194, IN, 'Ingestion'),
    (r'i3.1\t.smali', 80, IN, 'Ingestion'),
    (r'j3.1\i.smali', 180, UI, 'Experience'),
    (r'C\I.smali', 1807, UI, 'Experience'),
]

for rel, ln, old, new in FIX:
    p = os.path.join(args.smali_dir, rel)
    with open(p, encoding='utf-8') as f:
        lines = f.readlines()
    idx = ln - 1
    assert ('"' + old + '"') in lines[idx], (rel, ln, lines[idx])
    lines[idx] = lines[idx].replace('"' + old + '"', '"' + new + '"')
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.writelines(lines)
    print('reverted', rel, ln, '->', new)
print('done, total', len(FIX))
