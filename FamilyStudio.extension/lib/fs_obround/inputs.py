# -*- coding: utf-8 -*-
import os
import re
from decimal import Decimal


def size(length, width, bound):
    values = [v.strip().replace(',', '.') for v in (length, width)]
    if not all(re.match(r'^(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)$', v) for v in values):
        raise ValueError('Enter positive millimeters without digit grouping.')
    a, b = [Decimal(v) for v in values]
    limit = max(Decimal('0.8'), Decimal('%.6f' % bound))
    if b <= limit or a-b <= limit:
        raise ValueError('B and L minus B must each exceed %g mm.' % float(limit))
    l, w = float(a), float(b)
    if not (l > w > 0 and l < float('inf')):
        raise ValueError('Enter distinct, finite dimensions.')
    def canonical(v):
        v = v.rstrip('0').rstrip('.') if '.' in v else v
        v = v.lstrip('0')
        return '0'+v if v.startswith('.') else v
    names = [canonical(v) for v in values]
    return l, w, u' \u00d7 '.join(names) + ' mm'


def preview(l, b, width, height):
    scale = min((width-128.)/l, (height-60.)/b)
    w, h = l*scale, b*scale
    return (width-70-w)/2., (height+26-h)/2., w, h


def destination(folder, name):
    if not name or name.strip(' .') != name or re.search(r'[\\/:*?"<>|{}\[\];\x00-\x1f]', name) or name.lower().endswith('.rfa'):
        raise ValueError('Use a valid Family name without a file extension.')
    if re.match(r'^(con|nul|aux|prn|com[1-9]|lpt[1-9])(\.|$)', name, re.I):
        raise ValueError('This name is reserved by Windows.')
    if not os.path.isdir(folder):
        raise ValueError('Choose an existing output folder.')
    path = os.path.join(folder, name+'.rfa')
    if os.path.exists(path):
        raise ValueError('File already exists. Change the Family name or folder.')
    return path


def discover(root):
    if not root or not os.path.isdir(root):
        return ''
    found = []
    for parent, dirs, files in os.walk(root):
        if parent != root:
            dirs[:] = []
        for filename in files:
            lower = filename.lower()
            if lower.endswith('.rft') and 'structural column' in lower:
                found.append((lower != 'metric structural column.rft', os.path.join(parent, filename)))
    return sorted(found)[0][1] if found else ''


def request(length, width, bound, folder, name, template, load, existing):
    l, b, initial = size(length, width, bound)
    path = destination(folder, name)
    if not template.lower().endswith('.rft') or not os.path.isfile(template):
        raise ValueError('Choose a native Structural Column template (.rft).')
    if load and name.lower() in existing:
        raise ValueError('Family exists in project. Rename it or use Save only.')
    return dict(raw=(length, width), l=l, b=b, initial=initial, path=path, name=name, template=template, load=load)
