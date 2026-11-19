"""What error(s) can you find in the histogram? (DIS 4e 3.4.8, BEG 3e 2.3.8; BEG3 2.3 "Title, Axes,
Source", "Scaling of Graphs", Exercise 8; BEG3 2.2 and DIS4 3.3 on histograms.)

The picture is an image the gate cannot measure, so the spec names each picture's errors, read from
the picture itself (its SVG or a person's look) and recorded with the evidence:
  {"topic": "histogram_error", "picture": "C",
   "pictures": {"764eea1b": {"errors": ["widths"], "evidence": "x labels 55,70,74,...: widths 15,4,4,4,4,9"}}}
Error names and the words a choice uses for them:
  widths     different widths / class widths are not the same
  touch      bars do not touch / not touching
  nolabel    axes are not labeled / no labels
  notitle    no title / title is missing
  mislabel   mislabeled
  swapped    swapped
  large      vertical scale is too large
  zero       does not start at zero
A choice that names a misconception (the bars SHOULD NOT touch, the vertical scale should be labeled
Percentage, the distribution is not symmetric or is skewed) names no error.

Judged on every version: the picture is known to the spec; the keyed choice names exactly the
picture's errors; no wrong choice names one of them; every wrong choice has its own feedback; for
unequal classes, the screen-reader description's horizontal labels really give unequal widths.
"""
import re

from .gate_text_common import norm, wording_checks

TOPIC_NAMES = ('histogram_error',)
FAMILY = {}
WORDS = {'widths': (r'different widths', r'widths are not the same', r'widths are not equal'),
         'touch': (r'do not touch', r'not touching'),
         'nolabel': (r'axes are not labeled', r'no labels'),
         'notitle': (r'no title', r'title is missing', r'missing its title'),
         'mislabel': (r'mislabeled', r'on the wrong axes'),
         'swapped': (r'swapped',),
         'large': (r'scale is too large',),
         'zero': (r'(does not|doesn.t) start at zero',)}
MISCONCEPTION = (r'should not touch', r'labeled percentage', r'not symmetric', r'skewed')


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def named(text):
    t = text.lower()
    if any(re.search(p, t) for p in MISCONCEPTION):
        return set()
    return {e for e, ps in WORDS.items() if any(re.search(p, t) for p in ps)}


def _pic(q, row, spec):
    c = str(q.cell(spec.get('set') or next(iter(q.sets)), spec['picture'], row) or '')
    m = re.search(r'/([0-9a-f]{8})-[0-9a-f-]+\.(?:svg|png|jpe?g)', c)
    return (m.group(1) if m else None), c


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    pid, cell = _pic(q, row, spec)
    info = (spec.get('pictures') or {}).get(pid)
    if not info:
        return [('ERROR', 'he-unknown-picture', 'the picture is not in the spec, so its errors are not known.', str(pid))]
    want = set(info['errors'])
    out = []
    for a in unit.get('answers') or []:
        t = norm(q.render(a.get('text') or '', row))
        got = named(t)
        keyed = (a.get('credit') or 0) >= 100
        if keyed and got != want:
            out.append(('ERROR', 'he-wrong-key', 'the keyed choice does not name the picture\'s error(s).',
                        'picture %s has %s; key "%s" names %s' % (pid, sorted(want), t, sorted(got))))
        if not keyed and got & want:
            out.append(('ERROR', 'he-second-right', 'a wrong choice names an error the picture has.', t))
        if not keyed and not norm(q.render(a.get('explainError') or '', row)).strip():
            out.append(('ERROR', 'he-no-feedback', 'a wrong choice has no feedback of its own.', t))
    if sum(1 for a in unit.get('answers') or [] if (a.get('credit') or 0) >= 100) != 1:
        out.append(('ERROR', 'he-keys', 'the screen does not have exactly one keyed choice.', ''))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    pid, cell = _pic(q, row, spec)
    info = (spec.get('pictures') or {}).get(pid) or {}
    if 'widths' in info.get('errors', []):
        # the horizontal labels: boundaries ("x-axis ... labeled as 55, 70, ...") or class middles
        # ("the values 75.5, 90, ... under the bars"); either way unequal steps mean unequal classes
        m = (re.search(r'x-axis[^.]*?labeled as ([\d., and]+)', cell)
             or re.search(r'values ([\d., and]+?) (?:are )?under the bars', cell))
        nums = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', m.group(1))] if m else []
        if len(nums) < 3 or len({b - a for a, b in zip(nums, nums[1:])}) < 2:
            out.append(('ERROR', 'he-widths', 'stem', 'the description\'s horizontal labels do not give unequal class '
                        'widths.', str(nums)))
    return out
