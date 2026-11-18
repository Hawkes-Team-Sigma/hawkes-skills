"""Topic calculators for the practice student.

Each topic works the answers out from a version's raw inputs, on its own, so a wrong
formula in the question cannot confirm itself. A topic module provides:

  FAMILY                 {family: plain name}, e.g. {'me': 'margin of error'}
  family_of_text(question, prefix) -> family or None
                         what a free-response screen asks for, read from its words
  quantities(q, row, spec) -> {name: {'family', 'kind', 'value', 'label', 'tags',
                                      'feedback_expected'}}
                         kind 'right' = a legitimate route (table, each technology);
                         kind 'wrong' = a real misconception. value is a Decimal, or
                         a tuple of Decimals for a screen with several boxes.
  check_choice(q, row, unit, spec, label) -> list of findings, or None when the
                         topic does not judge that multiple-choice screen
  check_version(q, row, spec) -> list of findings: data, conditions, wording
  restrict(Q, text)      optional: a Step-By-Step step that names its method or shows
                         the value it uses accepts only the matching routes
  extra(q, row, spec, unit) optional: quantities only one screen asks for
  load(q, row, spec)     optional: {what: value} for what makes one version more work
                         than another ("number of data values", "mean is a whole
                         number"); every version must give the same values. A name
                         starting "number of" is an ERROR when versions differ, the rest WARN

A finding is (level, code, [where,] message[, example]); level is ERROR, WARN or NOTE.
Add a topic here and in TOPICS, then name it in the lesson's spec file.

Auto-registration (2026-11-17): a new module in this folder that defines
TOPIC_NAMES = ('name', ...) is registered under each of those names without
editing this file, so several topics can be added at the same time.
"""
import importlib
import pkgutil

from . import one_var_spread, two_sample_t, two_sample_z, two_set_cv, empirical_rule, chebyshev, grouped_spread, variance_ci

TOPICS = {
    'two_sample_t_ci': two_sample_t,
    'two_sample_z_ci': two_sample_z,
    'one_var_spread': one_var_spread,
    'two_set_cv': two_set_cv,
    'empirical_rule': empirical_rule,
    'chebyshev': chebyshev,
    'grouped_spread': grouped_spread,
    'variance_ci': variance_ci,
}

for _m in pkgutil.iter_modules(__path__):
    _mod = importlib.import_module(__name__ + '.' + _m.name)
    for _n in getattr(_mod, 'TOPIC_NAMES', ()):
        if _n in TOPICS and TOPICS[_n] is not _mod:
            raise ValueError('topic name %r is defined twice' % _n)
        TOPICS[_n] = _mod


def get(name):
    return TOPICS.get(name) if name else None
