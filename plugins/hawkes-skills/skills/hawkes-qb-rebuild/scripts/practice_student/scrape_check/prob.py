"""Probability and counting: CHANCE, ADDCOUNT, CLSPROB, PROBRUL2, PROBRULE, PROBITY, COUNTING,
PERMUT, COMBIN, APPROX.

Usage: python3 prob.py [EXE ...]   (writes report_prob.json)"""
import math
import re
import sys
from fractions import Fraction as F
from itertools import product

from scipy import stats

import dp_core
from dp_core import copy_rows, nums, rhu

EXES = ['CHANCE', 'ADDCOUNT', 'CLSPROB', 'PROBRUL2', 'PROBRULE', 'PROBITY', 'COUNTING', 'PERMUT', 'COMBIN', 'APPROX']
C = math.comb
P = math.perm
WORDNUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
           'ten': 10, 'eleven': 11, 'twelve': 12, 'all': None}


def wn(w):
    w = w.lower()
    return int(w) if w.isdigit() else WORDNUM.get(w)


def handle(exe, seed, p, i):
    q = (p['q'] or '').replace('−', '-')
    qd = p['qd'] or ''
    desc = p['desc'] or ''
    ask = (qd + ' ' + desc).strip()
    full = re.sub(r'\s+', ' ', q + ' ' + ask)
    key = p['key']
    global SEED
    SEED = seed
    fn = globals().get('h_' + exe)
    return fn(q, ask, full, key) if fn else None


def word_key(key, ok):
    return ('match', '') if ok else ('mismatch', f'key {key[:60]!r}')


# ---------- CHANCE: expected value of a game ----------

def card_rank(word):
    order = ['two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'jack', 'queen', 'king', 'ace']
    return order.index(word) + 1 if word in order else None


def h_CHANCE(q, ask, full, key):
    t = full
    win = lose = None
    pw = None
    terms = None
    m = re.search(r'win \$ ([\d.,]+)[^$]*pay (?:me|your friend) \$ ([\d.,]+)', t) or \
        re.search(r'pay you \$ ([\d.,]+)[^$]*pay (?:me|your friend) \$ ([\d.,]+)', t)
    if m:
        win, lose = float(m.group(1).replace(',', '')), float(m.group(2).replace(',', ''))
    m = re.search(r'There are (\d+) (\w+) balls and (\d+) (\w+) balls in an urn\. You will draw (\d+) balls from the urn\. If you draw (\d+) or (less|more) (\w+) balls', t)
    if m:
        a, ca, b, cb, n, k, how, col = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4), int(m.group(5)), int(m.group(6)), m.group(7), m.group(8)
        K = a if col == ca else b
        N = a + b
        tot = C(N, n)
        rng = range(0, k + 1) if how == 'less' else range(k, n + 1)
        pw = F(sum(C(K, j) * C(N - K, n - j) for j in rng), tot)
        terms = sum(rhu(C(K, j) * C(N - K, n - j) / tot, 4) for j in rng)   # each P(X = j) rounded first
    m = re.search(r'sum of the two dice is (\d+) or (more|less)', t)
    if m:
        k = int(m.group(1))
        pw = F(sum(1 for x, y in product(range(1, 7), repeat=2) if (x + y >= k if m.group(2) == 'more' else x + y <= k)), 36)
    m = re.search(r'Flip a coin (\d+) times\. If you get (\d+) (heads|tails) or (less|more)', t)
    if m:
        n, k = int(m.group(1)), int(m.group(2))
        rng = range(0, k + 1) if m.group(4) == 'less' else range(k, n + 1)
        pw = F(sum(C(n, j) for j in rng), 2 ** n)
    m = re.search(r'made (\d+) out of (\d+) free throws\. If the player makes the next (?:(\d+) )?free throws?', t)
    if m:
        pw = F(int(m.group(1)), int(m.group(2))) ** int(m.group(3) or 1)
    m = re.search(r'draw a (jack|queen|king|ace) or lower', t)
    if m:
        pw = F(4 * card_rank(m.group(1)), 52)
    m = re.search(r'draw a card with a value of (\w+) or less', t)
    if m:
        pw = F(4 * (card_rank(m.group(1)) or 0), 52)
    m = re.search(r'throw exactly (\w+) heads? in (\w+) tosses', t)
    if m:
        k, n = wn(m.group(1)), wn(m.group(2))
        pw = F(C(n, k), 2 ** n)
    m = re.search(r'toss a coin and get an? (head|tail) and throw a die and get an? (\w+) you win', t)
    if m:
        pw = F(1, 12)
    m = re.search(r'draw two (\w+) on two consecutive draws with replacement', t)
    if m:
        pw = F(1, 16)
    m = re.search(r'draw (an? \w+(?: card)?) then (an? \w+(?: card)?) on two consecutive draws (with|without) replacement', t)
    if m:
        a, b = card_pred(m.group(1)), card_pred(m.group(2))
        if a and b:
            if m.group(3) == 'with':
                pw = F(count(a) * count(b), 52 * 52)
            else:
                pw = F(sum(count(b, [d for d in DECK if d != c]) for c in DECK if a(c)), 52 * 51)
    m = re.search(r'two cards without replacement from a standard deck\. If both cards are (\w+)', t)
    if m:
        pw = F(13 * 12, 52 * 51) if m.group(1) in ('clubs', 'hearts', 'spades', 'diamonds') else \
            F(4 * 3, 52 * 51) if m.group(1) in ('aces', 'kings', 'queens', 'jacks') else None
    if pw is None or win is None:
        return None
    ev = pw * F(str(win)) - (1 - pw) * F(str(lose))
    pr = rhu(float(pw), 4)
    ev4 = round(pr * win - (1 - pr) * lose, 9)    # the probability rounded to four places first
    m = re.search(r'(?:played this game|bet is made) (\d+) times', ask)
    evt = round(terms * win - (1 - terms) * lose, 9) if terms is not None else None
    if m:
        n = int(m.group(1))
        out = {'tech': float(ev) * n, 'rounded expected value times the plays': rhu(float(ev), 2) * n,
               'probability rounded to 4 places': ev4 * n, 'both rounded': rhu(ev4, 2) * n}
        if evt is not None:
            out['terms rounded to 4 places'] = rhu(evt, 2) * n
        return out
    out = {'tech': float(ev), 'probability rounded to 4 places': ev4}
    if evt is not None:
        out['terms rounded to 4 places'] = evt
    return out


# ---------- counting ----------

def h_COUNTING(q, ask, full, key):
    t = q.strip()
    m = re.fullmatch(r'([CP]) (\d+) (\d+)(?: ([CP]) (\d+) (\d+))?', t)
    if m:
        def f(kind, a, b):
            r, n = sorted((int(a), int(b)))
            return C(n, r) if kind == 'C' else P(n, r)
        v = F(f(*m.group(1, 2, 3)))
        if m.group(4):
            v = v / f(*m.group(4, 5, 6))
        return {'tech': v}
    if re.fullmatch(r'[\d!()\s-]+', t) and '!' in t:
        terms = re.findall(r'\(\s*(\d+)\s*-\s*(\d+)\s*\)\s*!|(\d+)\s*!', t)
        vals = [math.factorial(int(a) - int(b)) if a else math.factorial(int(c)) for a, b, c in terms]
        v = F(vals[0])
        for x in vals[1:]:
            v /= x
        return {'tech': v}
    m = re.search(r'choose from (\d+) different TVs, (\d+) types of surround sound systems, and (\d+) types', full)
    if m:
        return {'tech': int(m.group(1)) * int(m.group(2)) * int(m.group(3))}
    m = re.search(r'(\d+) people in an office with (\d+) different phone lines', full)
    if m:
        return {'tech': C(int(m.group(1)), int(m.group(2)))}
    m = re.search(r'remaining (\d+) spots available[^.]*\. If there are (\d+) eligible', full)
    if m:
        return {'tech': P(int(m.group(2)), int(m.group(1)))}
    m = re.search(r'choose (\d+) pizza toppings from a menu of (\d+) toppings', full)
    if m:
        return {'tech': C(int(m.group(2)), int(m.group(1)))}
    m = re.search(r'get up to (\d+) toppings.*probability that you get (\d+) toppings?', full)
    if m:
        n, k = int(m.group(1)), int(m.group(2))
        return {'tech': F(C(n, k), 2 ** n)}
    m = re.search(r'You have (\d+) girls and (\d+) boys\. .*alternate', full)
    if m:
        g, b = int(m.group(1)), int(m.group(2))
        if g == b:
            return {'tech': 2 * math.factorial(g) * math.factorial(b)}
        return {'tech': math.factorial(g) * math.factorial(b)}
    m = re.search(r'with (\d+) letters followed by (\d+) (even|odd) digits between (\d+) and (\d+)', full)
    if m:
        L, D = int(m.group(1)), int(m.group(2))
        pool = [d for d in range(int(m.group(4)), int(m.group(5)) + 1) if d % 2 == (0 if m.group(3) == 'even' else 1)]
        return {'tech': P(26, L) * P(len(pool), D)}
    return None


def h_PERMUT(q, ask, full, key):
    m = re.search(r'An? (\d+) -sided die is rolled (\d+) times', full)
    if m:
        return {'tech': int(m.group(1)) ** int(m.group(2))}
    m = re.search(r'A coin is tossed (\d+) times\. How many different outcomes', full)
    if m:
        return {'tech': 2 ** int(m.group(1))}
    m = re.search(r'There are (\d+) types of drinks to choose from, (\d+) types of sandwiches, and (\d+) types of chips', full)
    if m:
        return {'tech': int(m.group(1)) * int(m.group(2)) * int(m.group(3))}
    m = re.search(r'select (\d+) songs from a list of (\d+) songs', full)
    if m:
        return {'tech': P(int(m.group(2)), int(m.group(1)))}
    m = re.search(r'collar for each of his (\d+) \w+\. The collars come in a choice of (\d+) different colors', full)
    if m:
        k, n = int(m.group(1)), int(m.group(2))
        return {'tech': n ** k if 'are allowed' in ask else P(n, k)}
    m = re.search(r'consist of (\d+) letters followed by (\d+) (?:numbers|digits)', full)
    if m:
        L, D = int(m.group(1)), int(m.group(2))
        allowed = re.search(r'(?<!not )allowed', full) and not re.search(r'not allowed', full)
        return {'tech': 26 ** L * 10 ** D if allowed else P(26, L) * P(10, D)}
    m = re.search(r'rolls a standard six-sided die (\d+) times\. In how many ways can he get (\d+) \w+, (\d+) \w+, and (\d+) \w+', full)
    if m:
        n, a, b, c = map(int, m.groups())
        if a + b + c == n:
            return {'tech': math.factorial(n) // (math.factorial(a) * math.factorial(b) * math.factorial(c))}
        return {'tech': math.factorial(n) // (math.factorial(a) * math.factorial(b) * math.factorial(c) * math.factorial(n - a - b - c)) * 3 ** (n - a - b - c)}
    return None


def h_COMBIN(q, ask, full, key):
    m = re.search(r'delegation of (\d+) \w+, (\d+) \w+, and (\d+) \w+ be selected from a group of (\d+) \w+, (\d+) \w+, and (\d+) \w+', full)
    if m:
        a, b, c, A, B, Cc = map(int, m.groups())
        return {'tech': C(A, a) * C(B, b) * C(Cc, c)}
    m = re.search(r'consists of (\d+) senators and (\d+) representatives\. How many ways can a subcommittee of (\d+) be formed if at least (\d+) of the members must be (senators|representatives)', full)
    if m:
        S, R, n, k = map(int, m.group(1, 2, 3, 4))
        X, Y = (S, R) if m.group(5) == 'senators' else (R, S)
        return {'tech': sum(C(X, j) * C(Y, n - j) for j in range(k, n + 1))}
    m = re.search(r'tosses a coin (\d+) times\. In how many ways can he get (\d+) (heads|tails)', full)
    if m:
        return {'tech': C(int(m.group(1)), int(m.group(2)))}
    m = re.search(r'toss a coin (\d+) times so that the number of (?:heads|tails) is between (\d+) and (\d+) inclusive', full)
    if m:
        n, a, b = map(int, m.groups())
        return {'tech': sum(C(n, j) for j in range(a, b + 1))}
    m = re.search(r'a coin is tossed (\d+) times, and then a standard six-sided die is rolled (\d+) times, and finally a group of (\w+) cards are drawn from a standard deck of (\d+) cards without replacement', full)
    if m:
        k = wn(m.group(3))
        return {'tech': 2 ** int(m.group(1)) * 6 ** int(m.group(2)) * C(int(m.group(4)), k)}
    m = re.search(r'How many ways can (\d+) \w+ and (\d+) \w+ be chosen from a shipment of (\d+) \w+ and (\d+) \w+', full)
    if m:
        a, b, A, B = map(int, m.groups())
        return {'tech': C(A, a) * C(B, b)}
    m = re.search(r'(\d+) cards are drawn from a standard deck of (\d+) playing cards', full)
    if m:
        return {'tech': C(int(m.group(2)), int(m.group(1)))}
    return None


def groups_in(text):
    """'7 blues, 5 rock, 5 country, and 7 hip-hop songs' -> [(7, 'blues'), ...]."""
    return [(int(n), w) for n, w in re.findall(r'(\d+) ([a-zA-Z\'-]+(?: [a-z]+)?)(?:,| and|\b)', text)]


def h_ADDCOUNT(q, ask, full, key):
    t = full
    m = re.search(r'contains (\d+) red, (\d+) orange, and (\d+) green jellybeans\. What is the probability of reaching into the bag and randomly withdrawing (\d+) jellybeans such that the number of red ones is (\d+) , the number of orange ones is (\d+) , and the number of green ones is (\d+)', t)
    if m:
        r, o, g, n, a, b, c = map(int, m.groups())
        return {'tech': F(C(r, a) * C(o, b) * C(g, c), C(r + o + g, n))}
    m = re.search(r'contains (\d+) (\w+) and (\d+) (\w+) jellybeans\. How many ways can (\d+) jellybeans be withdrawn from the bag so that the number of (\w+) ones withdrawn will be (less than|more than|at least|at most) (\d+)', t)
    if m:
        A, ca, B, cb, n, col, how, k = m.groups()
        A, B, n, k = int(A), int(B), int(n), int(k)
        X, Y = (A, B) if col == ca else (B, A)
        rng = {'less than': range(0, k), 'more than': range(k + 1, n + 1), 'at least': range(k, n + 1), 'at most': range(0, k + 1)}[how]
        return {'tech': sum(C(X, j) * C(Y, n - j) for j in rng)}
    m = re.search(r'there are (\d+) ([\w-]+(?: [\w-]+)?) majors and (\d+) ([\w-]+(?: [\w-]+)?) majors\. (\d+) students are randomly selected to present a topic\. What is the probability that (at least|at most|exactly) (\d+) of the \d+ students selected (?:is|are) (?:a |an )?([\w -]+?) majors?\b', t)
    if m:
        A, na, B, nb, n, how, k, which = m.groups()
        A, B, n, k = int(A), int(B), int(n), int(k)
        X, Y = (A, B) if which.strip() == na else (B, A)
        rng = {'at least': range(k, n + 1), 'at most': range(0, k + 1), 'exactly': [k]}[how]
        return {'tech': F(sum(C(X, j) * C(Y, n - j) for j in rng), C(A + B, n))}
    m = re.search(r'shipment of (\d+) \w+, (\d+) are defective\. (\d+) of the \w+ are selected at random without replacement\. What is the probability that (\d+) of the', t)
    if m:
        N, K, n, k = map(int, m.groups())
        return {'tech': F(C(K, k) * C(N - K, n - k), C(N, n))}
    m = re.search(r'A coin is tossed (\d+) times\. What is the probability that the number of (?:heads|tails) obtained will be (at least |at most |between )?(\d+)(?: and (\d+) inclusive)?', t)
    if m:
        n, how, k, k2 = int(m.group(1)), (m.group(2) or '').strip(), int(m.group(3)), m.group(4)
        rng = {'at least': range(k, n + 1), 'at most': range(0, k + 1), 'between': range(k, int(k2 or k) + 1), '': [k]}[how]
        return {'tech': F(sum(C(n, j) for j in rng), 2 ** n)}
    m = re.search(r'(\d+) cards are drawn from a standard deck without replacement\. What is the probability that at least one of the cards drawn is an? (\w+)', t)
    if m:
        n = int(m.group(1))
        pr = card_pred(re.search(r'at least one of the cards drawn is (an? [\w ]+?)\?', t).group(1))
        K = count(pr) if pr else None
        return {'tech': 1 - F(C(52 - K, n), C(52, n))} if K else None
    m = re.search(r'can have up to (\w+) toppings', t)
    if m and re.search(r'gets just', t):
        return {'tech': F(1, 2 ** wn(m.group(1)))}
    m = re.search(r'has (\d+) [\w ]+? and (\d+) [\w ]+? to plant in one row', t)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        tot = math.factorial(a + b)
        if 'alternate' in t:
            ways = 2 * math.factorial(a) * math.factorial(b) if a == b else (math.factorial(a) * math.factorial(b) if abs(a - b) == 1 else 0)
        else:
            ways = 2 * math.factorial(a) * math.factorial(b)
        return {'tech': F(ways, tot)}
    # the cases built from groups: sandwiches, pizzas, menus
    m = re.search(r'composed of (\d+) different (\w+) and (\d+) different (\w+) wrapped up in a tortilla\. If there are (\d+) \w+, (\d+) \w+, and (\d+) types of tortilla', t)
    if m:
        a, _, b, _, A, B, T = m.groups()
        return {'tech': C(int(A), int(a)) * C(int(B), int(b)) * int(T)}
    m = re.search(r'contains (\d+) different meats and (\d+) different vegetables\. The customer can select any one of (\d+) types of crust\. If there are (\d+) meats and (\d+) vegetables', t)
    if m:
        a, b, T, A, B = map(int, m.groups())
        return {'tech': C(A, a) * C(B, b) * T}
    m = re.search(r'consists of (\d+) different toppings and (\d+) different condiments\. How many different super subs can be made if there are (\d+) toppings, (\d+) condiments, and (\d+) types of bread', t)
    if m:
        a, b, A, B, T = map(int, m.groups())
        return {'tech': C(A, a) * C(B, b) * T}
    m = re.search(r'offers (\d+) types of crust, (\d+) toppings, and (\d+) kinds of cheese for the mega calzone\. How many different mega calzones can be made if a mega calzone (?:contains|consists of) (\d+) (?:type of )?crust, (\d+) toppings, and (\d+)', t)
    if m:
        T, A, B, t1, a, b = map(int, m.groups())
        return {'tech': C(T, t1) * C(A, a) * C(B, b)}
    m = re.search(r'serve (\d+) beverages, (\d+) appetizers, and (\d+) desserts.*?choose from (\d+) bottled drinks, (\d+) frozen appetizers, and (\d+) prepared desserts', t)
    if m:
        a, b, c, A, B, Cc = map(int, m.groups())
        return {'tech': C(A, a) * C(B, b) * C(Cc, c)}
    m = re.search(r'should include (\d+) vegetables, (\d+) fruits, and (\d+) whole grains\. At the grocery store, \w+ has a choice of (\d+) vegetables, (\d+) fruits, and (\d+) whole grains', t)
    if m:
        a, b, c, A, B, Cc = map(int, m.groups())
        return {'tech': C(A, a) * C(B, b) * C(Cc, c)}
    m = re.search(r'teams of (\d+) can be chosen from a group of (\d+) (\w+) and (\d+) (\w+) if each team must have at least (\w+) (\w+?)s? on it', t)
    if m:
        n, A, wa, B, wb, k, w = m.groups()
        n, A, B, k = int(n), int(A), int(B), wn(k)
        X, Y = (A, B) if wa.startswith(w[:4]) else (B, A)
        return {'tech': sum(C(X, j) * C(Y, n - j) for j in range(k, n + 1))}
    m = re.search(r'selections to (\d+) ([\w\' ]+?) and (\d+) ([\w\' ]+?)\.', t)
    if m:
        A, wa, B, wb = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
        m2 = re.search(r'combinations of (\d+) movies can (?:she|he) rent(?: if (?:she|he) wants at least (\w+) (\w+))?', ask or t)
        if m2:
            n = int(m2.group(1))
            if not m2.group(2):
                return {'tech': C(A + B, n)}
            k, w = wn(m2.group(2)), m2.group(3)
            X, Y = (A, B) if wa.split()[-1][:5] == w[:5] or wa[:5] == w[:5] else (B, A)
            return {'tech': sum(C(X, j) * C(Y, n - j) for j in range(k, n + 1))}
    # ordered lists: playlists, reading lists, lineups
    m = re.search(r'decide what (\d+) songs to play and in what order|pick (\d+) books to put on (?:his|her) reading list[^.]*order|choose (\d+) players to be in the batting lineup', t)
    if m:
        n = int(m.group(1) or m.group(2) or m.group(3))
        grp = re.search(r'(?:narrowed down to|choices to|There are) ((?:\d+ [\w-]+(?: [\w-]+)?,? )+and \d+ [\w-]+)', t)
        if not grp:
            return None
        gs = [(int(a), b) for a, b in re.findall(r'(\d+) ([\w-]+)', grp.group(1))]
        tot = sum(a for a, b in gs)
        if re.search(r'equal number of', t):
            k = n // len(gs)
            return {'tech': math.prod(C(a, k) for a, b in gs) * math.factorial(n)}
        m2 = re.search(r'no more than (\d+) ([\w-]+)', ask)
        if m2:
            k = int(m2.group(1))
            X = [a for a, b in gs if b.startswith(m2.group(2)[:4])][0]
            return {'tech': sum(C(X, j) * C(tot - X, n - j) for j in range(0, k + 1)) * math.factorial(n)}
        m2 = re.search(r'all (\d+) ([\w-]+)', ask)
        if m2:
            X = int(m2.group(1))
            return {'tech': C(tot - X, n - X) * math.factorial(n)}
        m2 = re.search(r'How many different reading lists|How many different lineups|how many different playlists', ask)
        return {'tech': P(tot, n)} if m2 else None
    m = re.search(r'(\d+) books to put on (?:his|her) reading list for the next school year\. (?:He|She) has narrowed down (?:his|her) choices to (\d+) novels and (\d+) plays', t)
    if m:
        n, A, B = map(int, m.groups())
        m2 = re.search(r'at least (\w+) (novel|play)', ask)
        if m2:
            k = wn(m2.group(1))
            X, Y = (A, B) if m2.group(2) == 'novel' else (B, A)
            return {'tech': sum(C(X, j) * C(Y, n - j) for j in range(k, n + 1))}
        return {'tech': C(A + B, n)}
    return None


# ---------- cards ----------

RANKS = ['two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'jack', 'queen', 'king', 'ace']
SUITS = ['heart', 'diamond', 'club', 'spade']
DECK = [(r, s_) for r in RANKS for s_ in SUITS]


def card_pred(phrase):
    """A test on (rank, suit) for 'a heart', 'a black card', 'the five of clubs', 'a face card'."""
    ph = re.sub(r'^(?:the |an? |another )', '', phrase.strip().lower()).rstrip('s')
    m = re.match(r'(\w+) of (\w+?)s?$', ph)
    if m and m.group(1) in RANKS and m.group(2) in SUITS:
        return lambda c, r=m.group(1), s2=m.group(2): c == (r, s2)
    if ph in SUITS:
        return lambda c, s2=ph: c[1] == s2
    if ph in RANKS:
        return lambda c, r=ph: c[0] == r
    if ph in ('black card', 'black'):
        return lambda c: c[1] in ('club', 'spade')
    if ph in ('red card', 'red'):
        return lambda c: c[1] in ('heart', 'diamond')
    if ph == 'face card':
        return lambda c: c[0] in ('jack', 'queen', 'king')
    return None


def count(pred, deck=DECK):
    return sum(1 for c in deck if pred(c))


# ---------- probability ----------

def h_PROBITY(q, ask, full, key):
    m = re.search(r'rolling a sum of (\d+) on a standard pair', full)
    if m:
        k = int(m.group(1))
        return {'tech': F(sum(1 for x, y in product(range(1, 7), repeat=2) if x + y == k), 36)}
    return None


def table2(q):
    """Two-way table from the Copy Data block: header names and rows {label: [counts]}."""
    if 'Copy Data' not in q:
        return None
    lines = [ln for ln in q.split('Copy Data', 1)[1].split('\n') if ln.strip()]
    rows = {}
    for ln in lines[1:]:
        m = re.match(r'(.*?)\s+((?:\d+\s*)+)$', ln.strip())
        if m:
            rows[m.group(1).strip()] = [int(v) for v in m.group(2).split()]
    head = lines[0]
    return head, rows


def find_row(rows, word):
    for k in rows:
        if k.lower().rstrip('s').startswith(word.lower().rstrip('s')[:5]):
            return k
    return None


def h_PROBRUL2(q, ask, full, key):
    t = full
    m = re.search(r'Three cards are drawn with replacement from a standard deck \. What is the probability that the first card will be (.+?), the second card will be (.+?), and the third card will be (.+?)\?', t)
    if m:
        ps = [card_pred(g) for g in m.groups()]
        if all(ps):
            return {'tech': math.prod(F(count(p_), 52) for p_ in ps)}
    m = re.search(r'probability of choosing (.+?) for the second card drawn, if the first card, drawn without replacement, was (.+?)\?', t)
    if m:
        a, b = card_pred(m.group(1)), card_pred(m.group(2))
        if a and b:
            return {'tech': F(sum(count(a, [d for d in DECK if d != c]) for c in DECK if b(c)), 51 * count(b))}
    m = re.search(r'probability of choosing (.+?) and then, without replacement, (.+?)\?', t)
    if m and 'standard deck' in t:
        a, b = card_pred(m.group(1)), card_pred(m.group(2))
        if a and b:
            return {'tech': F(sum(count(b, [d for d in DECK if d != c]) for c in DECK if a(c)), 52 * 51)}
    m = re.search(r'jar contains the following: (\d+) Pennies (\d+) Dimes (\d+) Nickels (\d+) Quarters', t)
    if m:
        cnt = dict(zip(['penny', 'dime', 'nickel', 'quarter'], map(int, m.groups())))
        picks = re.findall(r'\b(penny|pennies|dime|nickel|quarter)s?\b', ask.lower())
        picks = ['penny' if w.startswith('penn') else w for w in picks]
        repl = 'with replacement' in ask and 'without replacement' not in ask
        if not picks:
            return None
        pr, N, left = F(1), sum(cnt.values()), dict(cnt)
        for w in picks:
            pr *= F(left[w], N)
            if not repl:
                left[w] -= 1
                N -= 1
        return {'tech': pr}
    m = re.search(r'Out of (\d+) applicants for a job, (\d+) are (female|male) and (\d+) are \3 and have a graduate degree', t)
    if m:
        N, G, g, both = int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4))
        if re.search(r'has a graduate degree, given that they are', ask):
            return {'tech': F(both, G)}
        m2 = re.search(r'If (\d+) of the applicants have graduate degrees', ask)
        if m2:
            return {'tech': F(both, int(m2.group(1)))}
    m = re.search(r'A box contains (\d+) green marbles and (\d+) white marbles\. If the first marble chosen was a (green|white) marble, what is the probability of choosing, without replacement, (?:another|a) (green|white)', t)
    if m:
        cnt = {'green': int(m.group(1)), 'white': int(m.group(2))}
        cnt[m.group(3)] -= 1
        return {'tech': F(cnt[m.group(4)], sum(cnt.values()))}
    tb = table2(q)
    if tb:
        head, rows = tb
        cols = re.findall(r'(Males|Females|[\w-]+ majors|non-[\w-]+ majors)', head)
        tot = sum(sum(v) for v in rows.values())
        m = re.search(r'selects an? (\w+), given that (?:she|he) chooses randomly from only the (\w+)', ask) or \
            re.search(r'selects an? (\w+), given that (?:she|he) chooses an? (\w+)', ask)
        if m and cols:
            a, b = m.group(1), m.group(2)

            def cells(word):
                r = find_row(rows, word)
                if r:
                    return {(r, j) for j in range(len(cols))}
                for j, c in enumerate(cols):
                    if c.lower().rstrip('s').startswith(word.lower().rstrip('s')):
                        return {(k, j) for k in rows}
                return None
            A, B = cells(a), cells(b)
            if A and B:
                val = lambda S: sum(rows[k][j] for k, j in S)
                return {'tech': F(val(A & B), val(B))}
        m = re.search(r'probability that an? (\w+) ([\w-]+ major|male|female) and then (?:another|an?) (\w+) ([\w-]+ major|male|female)', ask)
        if m and cols:
            def cell(year, maj):
                r = find_row(rows, year)
                j = [i for i, c in enumerate(cols) if c.lower().startswith(maj.lower())]
                return rows[r][j[0]] if r and j else None
            x1, x2 = cell(m.group(1), m.group(2)), cell(m.group(3), m.group(4))
            if x1 is None or x2 is None:
                return None
            same = (m.group(1), m.group(2)) == (m.group(3), m.group(4))
            return {'tech': F(x1, tot) * F(x2 - (1 if same else 0), tot - 1)}
    return None


def h_PROBRULE(q, ask, full, key):
    t = full
    if 'could be a probability' in ask:
        v = nums(q)
        pct = '%' in q
        if len(v) == 2 and '%' not in q:
            val = v[0] / v[1]              # '3 7' is 3/7 with the bar lost
        elif v:
            val = v[0] / (100 if pct else 1)
        else:
            return None
        if '-' in q.strip()[:2]:
            val = -abs(val)
        return word_key(key, key.startswith('Yes') == (0 <= val <= 1))
    if 'can NOT be a probability' in ask:
        cells = [c.strip() for c in q.split(',')]
        bad = []
        for c in cells:
            v = nums(c)
            if not v:
                continue
            val = v[0] / v[1] if len(v) == 2 else v[0] / (100 if '%' in c else 1)
            if c.startswith('-'):
                val = -abs(val)
            if not 0 <= val <= 1:
                bad.append(c)
        kc = key.replace(' ', '')
        return word_key(key, len(bad) == 1 and bad[0].replace(' ', '') == kc)
    m = re.search(r'Out of (\d+) [\w ]+?, (\d+) are', t)
    if m and 'number of outcomes in the complement' in ask:
        return {'tech': int(m.group(1)) - int(m.group(2))}
    m = re.search(r'(\d+) % of ', q)
    if m and 'complement' in ask:
        kn = dp_core.parse_key(key)[0]
        return word_key(key, kn and abs(kn[0][0] - (100 - int(m.group(1)))) < 1e-9)
    m = re.search(r'A card is drawn from a standard deck of 52 playing cards \. What is the probability that the card will be (.+?) (or|and) (.+?)\?', t)
    if m:
        neg = m.group(3).startswith('not ')
        a, b0 = card_pred(m.group(1)), card_pred(m.group(3)[4:] if neg else m.group(3))
        b = (lambda c, f=b0: not f(c)) if neg and b0 else b0
        if a and b:
            op = (lambda c: a(c) or b(c)) if m.group(2) == 'or' else (lambda c: a(c) and b(c))
            return {'tech': F(count(op), 52)}
    m = re.search(r'A standard pair of six-sided dice is rolled\. What is the probability of rolling a sum (greater than or equal to|less than or equal to|greater than|less than) (\d+)', t)
    if m:
        k = int(m.group(2))
        op = {'greater than or equal to': lambda s: s >= k, 'less than or equal to': lambda s: s <= k,
              'greater than': lambda s: s > k, 'less than': lambda s: s < k}[m.group(1)]
        return {'tech': F(sum(1 for x, y in product(range(1, 7), repeat=2) if op(x + y)), 36)}
    m = re.search(r'A coin is tossed (\d+) times\. What is the probability of getting at least one', t)
    if m:
        return {'tech': 1 - F(1, 2 ** int(m.group(1)))}
    m = re.search(r'A box contains (\d+) large marbles and (\d+) small marbles\. Each marble is either green or white\. (\d+) of the large marbles are (green|white), and (\d+) of the small marbles are (green|white)\. If a marble is randomly selected from the box, what is the probability that it is (\w+) or (\w+)', t)
    if m:
        L, S, a, ca, b, cb, e1, e2 = m.groups()
        L, S, a, b = int(L), int(S), int(a), int(b)
        cnt = {('large', ca): a, ('large', 'green' if ca == 'white' else 'white'): L - a,
               ('small', cb): b, ('small', 'green' if cb == 'white' else 'white'): S - b}
        hit = sum(v for (sz, col), v in cnt.items() if e1 in (sz, col) or e2 in (sz, col))
        return {'tech': F(hit, L + S)}
    tb = table2(q)
    if tb and 'classifies its customers' in t:
        head, rows = tb
        tot = sum(sum(v) for v in rows.values())
        m = re.search(r'probability that a customer (.+?)\? Express', ask)
        if not m:
            return None
        ev = m.group(1)
        given = None
        if ', given that' in ev:
            ev, given = ev.split(', given that', 1)
        A = customer_set(ev, rows)
        if A is None:
            return None
        if given:
            G = customer_set(given, rows)
            if G is None:
                return None
            val = lambda S: sum(rows[k][j] for k, j in S)
            return {'tech': F(val(A & G), val(G))}
        return {'tech': F(sum(rows[k][j] for k, j in A), tot)}
    return None


RESID = {'apartment': 'Apartment', 'dorm': 'Dorm', 'parent': 'With Parent', 'sorority': 'Sorority', 'fraternity': 'Sorority',
         'other': 'Other'}


def customer_set(text, rows):
    """Cells (row, column) for 'is female and lives with her parents or is male and lives in a dorm',
    'is not male or does not live in a dorm'."""
    allc = {(k, j) for k in rows for j in (0, 1)}
    out = set()
    for clause in re.split(r' or (?=(?:is|does|lives|has|the customer)\b)', text.strip()):
        cur = set(allc)
        for atom in re.split(r' and (?=(?:is|does|lives|has|the customer)\b)', clause):
            a = atom.strip().lower()
            neg = bool(re.search(r'\bnot\b', a))
            S = None
            if re.search(r'\bfemale\b', a):
                S = {(k, 1) for k in rows}
            elif re.search(r'\bmale\b', a):
                S = {(k, 0) for k in rows}
            else:
                for word, lab in RESID.items():
                    if word in a:
                        r = [k for k in rows if k.startswith(lab)]
                        if r:
                            S = {(r[0], j) for j in (0, 1)}
                        break
            if S is None:
                return None
            cur &= (allc - S) if neg else S
        out |= cur
    return out


def h_CLSPROB(q, ask, full, key):
    t = full
    m = re.search(r'There are (\d+) identical plastic chips numbered (\d+) through (\d+)', t)
    if m:
        lo, hi = int(m.group(2)), int(m.group(3))
        N = hi - lo + 1
        a = ask.lower()
        m2 = re.search(r'chip numbered (\d+)', a)
        if m2:
            return {'tech': F(1, N)}
        m2 = re.search(r'(smaller than|less than|larger than|greater than|at most|at least) (\d+)', a)
        if m2:
            k = int(m2.group(2))
            cnt = {'smaller than': k - lo, 'less than': k - lo, 'larger than': hi - k, 'greater than': hi - k,
                   'at most': k - lo + 1, 'at least': hi - k + 1}[m2.group(1)]
            return {'tech': F(cnt, N)}
        if 'even' in a or 'odd' in a:
            return {'tech': F(sum(1 for v in range(lo, hi + 1) if v % 2 == (0 if 'even' in a else 1)), N)}
    m = re.search(r'Blonde \| Red \| Brown \| Black \| Gray \|\s*(\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+)', full)
    if m:
        cnt = dict(zip(['blonde', 'red', 'brown', 'black', 'gray'], map(int, m.groups())))
        m2 = re.search(r'will have (\w+) hair', ask)
        if m2 and m2.group(1).lower() in cnt:
            return {'tech': F(cnt[m2.group(1).lower()], sum(cnt.values()))}
    m = re.search(r'contains (\d+) green golf balls, (\d+) red golf balls, (\d+) blue golf balls, and (\d+) yellow golf balls.*?end up with an? (\w+) golf ball', t)
    if m:
        cnt = dict(zip(['green', 'red', 'blue', 'yellow'], map(int, m.groups()[:4])))
        return {'tech': F(cnt[m.group(5)], sum(cnt.values()))}
    m = re.search(r'A box contains (\d+) red marbles, (\d+) white marbles, and (\d+) blue marbles', t)
    if m:
        cnt = dict(zip(['red', 'white', 'blue'], map(int, m.groups())))
        N = sum(cnt.values())
        m2 = re.search(r'probability that it is (not )?(\w+)(?: or (\w+))?\?', ask)
        if m2:
            s = cnt[m2.group(2)] + (cnt[m2.group(3)] if m2.group(3) else 0)
            return {'tech': F(N - s if m2.group(1) else s, N)}
    m = re.match(r'\s*((?:[a-z]+ \| )+)\s*((?:\d+ \| )+)', q.replace('\n', ' ') + ' ')
    m2 = re.search(r'roll an? (\w+) on your next toss', t)
    if m and m2:
        names = [w.strip() for w in m.group(1).split('|') if w.strip()]
        vals = [int(v) for v in m.group(2).split('|') if v.strip()]
        if m2.group(1) in names:
            return {'tech': F(vals[names.index(m2.group(1))], sum(vals))}
    if 'A standard six-sided die is rolled' in t:
        m2 = re.search(r'rolling a number (equal to|greater than or equal to|less than or equal to|greater than|less than|at least|at most) (\d+)', ask)
        if m2:
            k = int(m2.group(2))
            op = {'equal to': lambda v: v == k, 'greater than or equal to': lambda v: v >= k, 'at least': lambda v: v >= k,
                  'less than or equal to': lambda v: v <= k, 'at most': lambda v: v <= k,
                  'greater than': lambda v: v > k, 'less than': lambda v: v < k}[m2.group(1)]
            return {'tech': F(sum(1 for v in range(1, 7) if op(v)), 6)}
        if re.search(r'rolling an? (even|odd) number', ask):
            return {'tech': F(3, 6)}
    m = re.search(r'A coin is tossed (\d+) times\.', t)
    if m and re.search(r'all (heads|tails)', ask):
        return {'tech': F(1, 2 ** int(m.group(1)))}
    if re.search(r'Empirical|Classical|Subjective|sample space|event|outcome', key):
        return ('skip', 'vocabulary')
    if key.startswith('{'):
        return ('skip', 'sample space listing')
    return None


def h_APPROX(q, ask, full, key):
    t = full
    m = re.search(r'probability that (exactly|at least|at most|no more than|no less than|fewer than|less than|more than|greater than) (\d+) out of (\d+) ', t)
    if not m:
        return None
    how, k, n = m.group(1), int(m.group(2)), int(m.group(3))
    region = {'exactly': ('between', k - .5, k + .5), 'at least': ('right', k - .5), 'no less than': ('right', k - .5),
              'at most': ('left', k + .5), 'no more than': ('left', k + .5), 'fewer than': ('left', k - .5),
              'less than': ('left', k - .5), 'more than': ('right', k + .5), 'greater than': ('right', k + .5)}[how]
    if 'best description of the area' in ask:
        if region[0] == 'between':
            want = f'Area between {region[1]:g} and {region[2]:g}'
        else:
            want = f'Area to the {region[0]} of {region[1]:g}'
        return word_key(key, key.strip() == want)
    m2 = re.search(r'is (\d+(?:\.\d+)?) % \.', t)
    if not m2:
        return None
    p = float(m2.group(1)) / 100
    if 'Specify whether the normal curve can be used' in ask:
        ok = n * p >= 10 and n * (1 - p) >= 10            # the team rule (author, 2026-10-25)
        return word_key(key, key.startswith('Yes') == ok)
    mu, sd = n * p, math.sqrt(n * p * (1 - p))
    N = stats.norm(mu, sd)
    A = lambda x, s=sd: rhu(stats.norm.cdf(rhu(round((x - mu) / s, 9), 2)), 4)
    s4 = rhu(sd, 3)
    if region[0] == 'between':
        tech, table, t4 = N.cdf(region[2]) - N.cdf(region[1]), A(region[2]) - A(region[1]), A(region[2], s4) - A(region[1], s4)
    elif region[0] == 'left':
        tech, table, t4 = N.cdf(region[1]), A(region[1]), A(region[1], s4)
    else:
        tech, table, t4 = N.sf(region[1]), 1 - A(region[1]), 1 - A(region[1], s4)
    return {'tech': tech, 'z-table': table, 'z-table, standard deviation rounded to 3 places first': t4}


# fraction-or-decimal keys whose decimal is not rounded to four places ('12 or 0.5') still count
if __name__ == '__main__':
    dp_core.run(sys.modules[__name__], sys.argv[1:] or EXES, 'prob')
