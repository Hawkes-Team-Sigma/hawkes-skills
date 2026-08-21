"""speech.py -- the spoken form of a keystroke, command or menu path.

Lifted verbatim from `mathml_speech.py` in the stat-tools automation folder,
which is the upstream copy and the one to change first. It is duplicated here
because a plugin script has to stand alone -- but the two must not drift: the
Function Finder and these widgets read the same cards aloud to the same
students, and a second implementation is exactly how "!=" ended up being
spoken "factorial equals" in one place and correctly in the other.

Public API:
    speak_text(s)              a formula, command or key sequence
    speak_text(s, path=True)   a menu path -- words, separators become "then"
"""
import re

# The single-character table, from the house symbol list.
LITERAL = {"=": "equals", "+": "plus", "-": "minus", "*": "times",
           "/": "divided by", "(": "open parenthesis", ")": "close parenthesis",
           ",": "comma", "<": "less than", ">": "greater than",
           "^": "to the power of", "%": "percent", "!": "factorial",
           "~": "is distributed as"}
SAY = {}

# ---------------------------------------------------------------------------
# speak_text -- the spoken form of a KEYSTROKE or COMMAND string
# ---------------------------------------------------------------------------
# `speak()` above handles MathML. This handles the other half of the binding
# rule: the <code> strings a card shows (an Excel formula, an R command, a
# menu path, a TI key sequence). Both halves lived in the Function Finder's own
# copy until 2026-08-20; they are here so every generator gets the same mouth.
#
# The bugs this table exists to prevent, all found in shipped twins:
#   !=            read "factorial equals"      (the "!" rule fired first)
#   <=            read "less than equals"
#   z*            read "z times"               -- it is the critical value
#   &mu;          read "and mu semicolon"      -- no named-entity handling
#   &#770;        read "and 770 semicolon"     -- no numeric-entity handling
#   STAT&rarr;Edit read "STAT and rarr semicolon Edit"
#   2nd           read "2 nd"                  -- split on the digit boundary

# Two-character operators, replaced BEFORE the single-character table.
PAIRS = (("!=", " not equal to "), ("<=", " less than or equal to "),
         (">=", " greater than or equal to "), ("==", " equals "),
         ("<>", " not equal to "), ("**", " to the power of "),
         ("<<-", " gets "), ("<-", " gets "))

# Named entities. Greek by name, per the house symbol table.
NAMED = {"alpha": "alpha", "beta": "beta", "gamma": "gamma", "delta": "delta",
         "theta": "theta", "lambda": "lambda", "mu": "mu", "pi": "pi",
         "rho": "rho", "sigma": "sigma", "tau": "tau", "chi": "chi",
         "phi": "phi", "omega": "omega", "Sigma": "the sum of",
         "Delta": "delta", "Phi": "capital Phi", "infin": "infinity",
         "le": "less than or equal to", "ge": "greater than or equal to",
         "ne": "not equal to", "sup1": "1", "sup2": "squared",
         "sup3": "cubed", "radic": "the square root of",
         "plusmn": "plus or minus", "middot": "times", "divide": "divided by",
         "deg": "degrees", "times": "times", "minus": "minus",
         # An arrow between two menu names is a separator: "STAT then Edit".
         "rarr": "then", "larr": "back to", "hellip": " ", "bull": " ",
         "prime": "prime", "Prime": "double prime", "frasl": "divided by",
         "ycirc": "y hat", "xcirc": "x hat", "pcirc": "p hat",
         "xmacr": "x bar", "ymacr": "y bar", "nbsp": " ",
         "rsaquo": "then"}

# Numeric entities the named table cannot reach.
NUMERIC = {"8321": "sub 1", "8322": "sub 2", "8323": "sub 3",
           "770": "hat", "772": "bar", "8315": "to the power of minus",
           "185": "1", "178": "squared", "179": "cubed", "39": "prime",
           "8734": "infinity", "8594": "then", "8592": "back to"}

_CRITICAL = re.compile(r"\b([ztFqr])\*")
_NUMENT = re.compile(r"&#(\d+);")
_TOKEN = re.compile(r"\d+\.\d+|[A-Za-z0-9_]+|\S")


# Decoded to their CHARACTERS before anything else, so a two-character
# operator written as entities is still seen as one operator. Leaving this to
# the named table turned "&lt;=" into "less than equals": "&lt;" was consumed
# as a word before the "<=" pair could match.
BASIC = {"&lt;": "<", "&gt;": ">", "&amp;": "&", "&quot;": '"',
         "&rsquo;": "'", "&lsquo;": "'", "&ldquo;": '"', "&rdquo;": '"',
         "&nbsp;": " ", "&hellip;": "...", "&mdash;": " -- ", "&ndash;": "-"}


def _resolve(s):
    for src, ch in BASIC.items():
        s = s.replace(src, ch)
    for src, word in PAIRS:
        s = s.replace(src, word)
    for name, word in NAMED.items():
        s = s.replace("&%s;" % name, " %s " % word)
    return _NUMENT.sub(
        lambda m: " %s " % (NUMERIC.get(m.group(1)) or SAY.get(m.group(1)) or ""),
        s)


def speak_text(code, path=False):
    """Spoken form of one command, formula, key sequence or menu path.

    path=True treats the string as a MENU PATH: it is words, not an
    expression, so only the separators are translated. Running a path through
    the operator table said "Independent minus Samples Proportions".
    """
    s = re.sub(r"<[^>]+>", "", code or "")
    if not path:
        # A chip can BE a menu path without being tagged as one -- "Analysis
        # &gt; Mean Inference &gt; One Sample" was read "greater than" three
        # times. Menu names are capitalised words; a comparison is not.
        segs = [x.strip() for x in re.split(r"\s*(?:&gt;|&rsaquo;|>|›)\s*", s)
                if x.strip()]
        if len(segs) > 1 and all(len(x) >= 3 and (x[0].isupper() or x[0].isdigit())
                                 for x in segs):
            path = True
    if path:
        parts = [p.strip() for p in re.split(r"\s*(?:&gt;|&rsaquo;|>|›)\s*", s)
                 if p.strip()]
        said = [re.sub(r"\s{2,}", " ", _resolve(p).replace("...", " ")).strip()
                for p in parts]
        return " then ".join(x for x in said if x)

    s = _resolve(s).replace("...", " ").strip()
    s = _CRITICAL.sub(r"\1 star ", s)          # z*, t*, F* are critical values
    out = []
    for tok in _TOKEN.findall(s):
        if re.match(r"^[A-Za-z0-9_]+$", tok):
            out.append(tok)
        elif tok == ".":
            out.append("dot")
        elif tok == ":":
            out.append("to")                    # A1:A4 -> "A1 to A4"
        elif tok == "?":
            out.append("question mark")
        elif tok in ('"', "'"):
            out.append("quote")
        elif tok == "&":
            out.append("and")               # Excel's concatenation operator
        elif tok in LITERAL:
            out.append(LITERAL[tok])
        else:
            out.append(tok)
    return re.sub(r"\s{2,}", " ", " ".join(out)).strip()
