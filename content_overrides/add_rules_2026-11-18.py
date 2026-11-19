"""Team skills: add the building rules from the BEG4 Ch5-6 Elite notes and close review (2026-11-18).
Shared sections get the same words in both team skills; stat-only lines go in the stat skill only.
Idempotent: a line already there is not added twice."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STAT = os.path.join(HERE, 'hawkes-beg-authoring-rules', 'SKILL.md')
ANY = os.path.join(HERE, 'hawkes-qb-authoring', 'SKILL.md')

GEE_OLD = ('- **Free response, definition form** (a part that is one calculation with one formula): the definition, '
           'the formula centred, what each variable is in this question, then "You may want to check your work and try again." '
           'No "Remember that" line and no list.')
GEE_NEW = GEE_OLD + ' The formula is shown in general form, never the line with this version\'s numbers put in (that line belongs in the Solution).'

VER_OLD = '5. **"a @Variable" must read right in every version** (no "a applicant").'
VER_NEW = (VER_OLD + '\n'
           '   - **Every version reads right**: the grammar follows the number ("1 hour", "1 success", "1 unit"; a '
           'number that is 1 in some version takes its unit from a cell); a fixed sentence that names a medium, a group, '
           'a purpose or a unit fits every version or becomes a cell ("unsafe water" cannot stay in a version about air '
           'quality); each choice\'s explanation answers that choice in every version (a choice cell that changes meaning '
           'needs an explanation cell too). Render and read every version, not only the first.')

CELL_OLD = '- A cell used inside an expression holds no LaTeX command (`6\\text{, }16` shows blank in Learn). A plain subscript cell such as `Q_{3}` is fine.'
CELL_NEW = (CELL_OLD + '\n'
            '- A sign that changes by version (<, >, =, ≈) sits in `<mo>` and its cell holds `&lt;`, `&gt;`, `=` or '
            '`≈`: a raw `<` breaks the MathML, and `\\gt` or `\\lt` in a cell shown through `<mtext>` prints as text '
            '("7.00 \\gt 3"). `=` only when the value is exact at the places shown, checked in every version.')

FIG_STAT_OLD = ('- **Accessible name**: the `<title>` is a short plain-text name and the description is an sr-only div, '
                'joined with `aria-describedby`.')
FIG_LINE = ('- **The description says exactly what is shaded**: "the area to the left of it" only when the whole left '
            'tail is shaded; a strip from the mean to the marker is "the area between the mean and that marker"; a left '
            'tail is "below", never "beyond". Name only labels that sit on the axis ("a mean of 100 labeled at the top of '
            'a dashed line"). A figure that shows a computed value comes after the step that computes it.')

FIG_ANY_OLD = ('A figure is an SVG with a short plain-text `<title>` and an sr-only description joined with '
               '`aria-describedby`; the description gives each detail once and names every labelled value.')

RD_OLD = ('7. **Real data (RD questions) match the cited source exactly.** The source is one short line, data source '
          'only, in italics at the bottom of the stem, and never repeated in a tutor field.')
RD_NEW = (RD_OLD + ' Check every count and statistic against the source before building, and say in the source line what '
          'each number is (the period it covers, and "compound average" or "mean").')

CHECK_STAT_OLD = '   - every calculation line gives its shown result in every version, with `=` or `≈` right for that version;'
CHECK_LINE = ('   - every version reads right: grammar with the number, sentences that fit that version\'s scenario, and '
              'each choice\'s explanation answering that choice;')
CHECK_ANY_OLD = ('   - every correct answer is correct, and every calculation line gives its shown result, with `=` or `≈` '
                 'right for that version;')


def edit(path, pairs):
    s = open(path, encoding='utf-8').read()
    for old, new in pairs:
        if new in s:
            continue
        assert s.count(old) == 1, (path, old[:60], s.count(old))
        s = s.replace(old, new)
    open(path, 'w', encoding='utf-8', newline='\n').write(s)


edit(STAT, [(GEE_OLD, GEE_NEW), (VER_OLD, VER_NEW), (CELL_OLD, CELL_NEW), (RD_OLD, RD_NEW),
            (FIG_STAT_OLD, FIG_STAT_OLD + '\n' + FIG_LINE) if False else (FIG_STAT_OLD, FIG_STAT_OLD),
            (CHECK_STAT_OLD, CHECK_STAT_OLD + '\n' + CHECK_LINE)])
# the stat figure bullet: insert the new line before "- **Accessible name**"
s = open(STAT, encoding='utf-8').read()
if FIG_LINE not in s:
    i = s.index(FIG_STAT_OLD)
    s = s[:i] + FIG_LINE + '\n' + s[i:]
    open(STAT, 'w', encoding='utf-8', newline='\n').write(s)
edit(ANY, [(GEE_OLD, GEE_NEW), (VER_OLD, VER_NEW), (CELL_OLD, CELL_NEW),
           (FIG_ANY_OLD, FIG_ANY_OLD + '\n\n' + FIG_LINE),
           (CHECK_ANY_OLD, CHECK_ANY_OLD + '\n' + CHECK_LINE)])
print('done')
