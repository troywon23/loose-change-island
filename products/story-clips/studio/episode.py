"""The episode file: read it, check it, fill in the defaults, put times on it.

Owner: architect. The format is defined in STUDIO_SPEC.md section 5. This module is the ONLY code that reads a
hand-written episodes/<id>.json. Every other module reads what this one writes, so that five people cannot end up
with five readings of the same shorthand:

    load(path)                      -> resolved episode (every shorthand expanded, every default filled in), or EpisodeError
    plan(ep, sentences, words)      -> the timed plan (seconds and frame numbers on every shot, cue and caption)
    dry_timeline(ep)                -> estimated sentences/words when there is no voice yet (storyboards)
    write_timeline(...)             -> how the voice track writes sentences.json and words.json
    split_words(text)               -> THE word splitter (anchors, words.json and captions all count words this way)

Command line (run from the product folder):

    python3 -m studio.episode validate episodes/<id>.json     check only; exit 0 = good, 1 = errors
    python3 -m studio.episode words    episodes/<id>.json     print every sentence with its words numbered
    python3 -m studio.episode vocab   [episodes/<id>.json]    print every name an episode may use
    python3 -m studio.episode plan     episodes/<id>.json     build/<id>/plan.json from the real voice timing
    python3 -m studio.episode plan     episodes/<id>.json --dry    build/<id>/dry/{sentences,words,plan}.json, no audio needed
"""
import bisect, copy, difflib, glob, hashlib, json, math, os, re, sys

from . import ROOT, STUDIO, FPS, WIDTH, HEIGHT, SAMPLE_RATE, SAMPLES_PER_FRAME, SPEC_VERSION, build_dir

VOCAB = json.load(open(os.path.join(STUDIO, "vocab.json"), encoding="utf-8"))
LIM = VOCAB["limits"]
OPEN_KINDS = ("set", "prop", "hair", "accessory", "costume", "effect")
REGISTER_RE = re.compile(r"\b(?:Studio|S)\.(set|prop|hair|accessory|costume|effect)\(\s*(['\"])([a-z][a-z0-9_]*)\2")
ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")
SID_RE = re.compile(r"^S\d+[a-z]?$")
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
ANCHOR_RE = re.compile(r"^(S\d+[a-z]?)(?::(.+?))?([+-]\d+(?:\.\d+)?)?$")
FUNC = set("a an the of to and in on at for from is it its he she we i you they was were be been as by with but or so "
           "that this his her their my our your if then than into onto up out off me him us do did had has no not".split())


# ============================================================ problems
class Problem:
    def __init__(self, level, path, msg):
        self.level, self.path, self.msg, self.line, self.where = level, tuple(path), msg, None, ""

    def __str__(self):
        return "%-7s %s%s%s" % (self.level.upper(), ("line %d  " % self.line) if self.line else "", (self.where + ": ") if self.where else "", self.msg)


class EpisodeError(Exception):
    """Raised with every error found, not just the first."""
    def __init__(self, problems, name=""):
        self.problems, self.name = problems, name
        Exception.__init__(self, "\n".join(str(p) for p in problems))


def suggest(word, options, n=3):
    m = difflib.get_close_matches(str(word), [str(o) for o in options], n=n, cutoff=0.6)
    return (' Did you mean "%s"?' % '" or "'.join(m)) if m else ""


def listing(options, limit=40):
    o = sorted(str(x) for x in options)
    return ", ".join(o[:limit]) + (" ..." if len(o) > limit else "")


# ============================================================ forgiving JSON reader (comments, trailing commas, line numbers)
class _Reader:
    """JSON plus // and /* */ comments and trailing commas. Refuses duplicate keys. Remembers the line of every value."""
    NUM = re.compile(r"-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?")

    def __init__(self, text, name):
        self.s, self.i, self.name, self.lines = text, 0, name, {}
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]

    def line(self, i=None):
        return bisect.bisect_right(self.starts, self.i if i is None else i)

    def fail(self, msg, i=None):
        i = self.i if i is None else i
        p = Problem("error", (), msg); p.line = self.line(i); p.where = "column %d" % (i - self.starts[p.line - 1] + 1)
        raise EpisodeError([p], self.name)

    def ws(self):
        s, n = self.s, len(self.s)
        while self.i < n:
            c = s[self.i]
            if c in " \t\r\n﻿": self.i += 1
            elif s.startswith("//", self.i):
                j = s.find("\n", self.i); self.i = n if j < 0 else j
            elif s.startswith("/*", self.i):
                j = s.find("*/", self.i + 2)
                if j < 0: self.fail("comment opened with /* is never closed")
                self.i = j + 2
            else: break

    def string(self):
        s, j = self.s, self.i + 1
        while True:
            if j >= len(s) or s[j] == "\n": self.fail('text opened with " is not closed on the same line')
            if s[j] == "\\": j += 2; continue
            if s[j] == '"': break
            j += 1
        try: v = json.loads(s[self.i:j + 1])
        except ValueError as e: self.fail("bad text value: %s" % e)
        self.i = j + 1
        return v

    def value(self, path):
        self.ws()
        if self.i >= len(self.s): self.fail("the file ends in the middle of a value (a bracket is not closed)")
        self.lines[path] = self.line()
        c = self.s[self.i]
        if c == '"': return self.string()
        if c == "{":
            self.i += 1; out = {}
            while True:
                self.ws()
                if self.s[self.i:self.i + 1] == "}": self.i += 1; return out
                if self.s[self.i:self.i + 1] != '"': self.fail('expected a "key" or } here (keys need double quotes)')
                at = self.i; k = self.string()
                if k in out: self.fail('the key "%s" is written twice in the same block (first on line %d)' % (k, self.lines[path + (k,)]), at)
                self.ws()
                if self.s[self.i:self.i + 1] != ":": self.fail('expected : after the key "%s"' % k)
                self.i += 1
                out[k] = self.value(path + (k,)); self.lines[path + (k,)] = self.line(at)
                self.ws()
                if self.s[self.i:self.i + 1] == ",": self.i += 1
                elif self.s[self.i:self.i + 1] != "}": self.fail('expected , or } after the value of "%s" (a comma is probably missing on the line above)' % k)
        if c == "[":
            self.i += 1; out = []
            while True:
                self.ws()
                if self.s[self.i:self.i + 1] == "]": self.i += 1; return out
                out.append(self.value(path + (len(out),)))
                self.ws()
                if self.s[self.i:self.i + 1] == ",": self.i += 1
                elif self.s[self.i:self.i + 1] != "]": self.fail("expected , or ] after item %d of this list (a comma is probably missing on the line above)" % len(out))
        for word, v in (("true", True), ("false", False), ("null", None)):
            if self.s.startswith(word, self.i): self.i += len(word); return v
        m = self.NUM.match(self.s, self.i)
        if m:
            self.i = m.end(); t = m.group(0)
            return float(t) if re.search(r"[.eE]", t) else int(t)
        self.fail("unexpected %r (text needs double quotes)" % self.s[self.i:self.i + 12])


def read_json(path):
    """-> (data, lines) where lines maps a path tuple such as ('shots', 3, 'chars', 'me') to its line number."""
    r = _Reader(open(path, encoding="utf-8").read(), os.path.basename(path))
    data = r.value(()); r.ws()
    if r.i < len(r.s): r.fail("extra text after the end of the episode")
    return data, r.lines


# ============================================================ words
def split_words(text):
    """The studio's one way to split a sentence into words: split at spaces; a piece with no letter or digit
    (a lone dash, an ellipsis) is glued to the word before it. Emphasis stars are not part of a word."""
    out = []
    for tok in text.replace("*", "").split():
        if out and not re.search(r"\w", tok): out[-1] += " " + tok
        else: out.append(tok)
    if len(out) > 1 and not re.search(r"\w", out[0]): out[1] = out[0] + " " + out[1]; out.pop(0)
    return out


def clean(word):
    """Lower case, letters digits and apostrophes only: how two spellings of a word are compared."""
    return re.sub(r"[^a-z0-9']", "", str(word).lower().replace("’", "'")).strip("'")


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w: return 2 * len(re.findall(r"\d", word)) or 1
    if len(w) <= 3: return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w); w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def caption_text(word, key=False):
    """What a caption shows for a written word: quotes and soft punctuation removed, ? and ! kept, key words in capitals."""
    t = re.sub(r"[\"“”‘()\[\]]", "", word)
    t = re.sub(r"[,.;:…—–]+$", "", t.strip()).strip(" -—–")
    t = t.strip("'") if t.count("'") != 1 or t[0] == "'" or t[-1] == "'" and not t.lower().endswith("s'") else t
    return (t.upper() if key else t) or word


# ============================================================ vocabulary (core lists + what the .js files register)
def scan_registrations(files):
    found = {k: {} for k in OPEN_KINDS}
    for f in files:
        try: src = open(f, encoding="utf-8").read()
        except OSError: continue
        for m in REGISTER_RE.finditer(src): found[m.group(1)].setdefault(m.group(3), os.path.relpath(f, ROOT))
    return found


def vocabulary(episode_path=None):
    """Every name an episode may use. Open kinds = core list in vocab.json + names registered in studio/render/*.js,
    studio/render/packs/*.js and the episode's own <id>.assets.js (found by scanning the text for Studio.<kind>('name' ...)."""
    files = sorted(glob.glob(os.path.join(STUDIO, "render", "*.js")) + glob.glob(os.path.join(STUDIO, "render", "packs", "*.js")))
    assets = None
    if episode_path:
        assets = re.sub(r"\.json$", "", episode_path) + ".assets.js"
        if os.path.exists(assets): files.append(assets)
        else: assets = None
    reg = scan_registrations(files)
    v = {k: set(VOCAB[k]["core"]) | set(reg[k]) for k in OPEN_KINDS}
    v["sfx"] = set(VOCAB["sfx"]["core"])
    for k in ("expr", "expr_mod", "pose", "action", "depth", "flags", "mood", "cue", "tint", "time", "transition", "move", "cap", "face"): v[k] = set(VOCAB[k])
    v["framing"] = set(VOCAB["framing"]); v["position"] = set(VOCAB["position"])
    v["registered"] = reg; v["assets"] = assets
    return v


def _token_classes():
    """Words allowed in a character's one-line form, each belonging to exactly one class."""
    t = {}
    def add(words, cls):
        for w in words:
            if w in t and t[w] != cls: raise AssertionError("vocab.json: '%s' is both a %s and a %s" % (w, t[w], cls))
            t[w] = cls
    add(VOCAB["expr"], "expr"); add(VOCAB["expr_alias"], "expr"); add(VOCAB["expr_mod"], "mod"); add(VOCAB["pose"], "pose")
    add(VOCAB["action"], "action"); add(VOCAB["position"], "pos"); add(VOCAB["position_alias"], "pos")
    add(VOCAB["face_token"], "face"); add(VOCAB["depth"], "depth"); add(VOCAB["flags"], "flag")
    return t


TOKENS = _token_classes()


# ============================================================ the resolver
class _Resolver:
    def __init__(self, raw, lines, path):
        self.raw, self.lines, self.file = raw, lines, path
        self.problems, self.V = [], vocabulary(path)
        self.sent_index, self.sent_words, self.shot_at = {}, {}, {}

    # ---- reporting
    def _add(self, level, path, msg):
        p = Problem(level, path, msg); self.problems.append(p); return p

    def err(self, path, msg): self._add("error", path, msg)
    def warn(self, path, msg): self._add("warning", path, msg)

    def locate(self, p):
        path = p.path
        for k in range(len(path), -1, -1):
            if path[:k] in self.lines: p.line = self.lines[path[:k]]; break
        if not path: p.where = ""; return
        head, rest = path[0], path[1:]
        if head == "shots" and rest and isinstance(rest[0], int):
            at = self.shot_at.get(rest[0]); p.where = "shot %d%s" % (rest[0] + 1, (" (at %s)" % at) if at is not None else ""); rest = rest[1:]
        elif head == "narration" and rest and isinstance(rest[0], int):
            p.where = "narration sentence %d" % (rest[0] + 1); rest = rest[1:]
        elif head == "sfx" and rest and isinstance(rest[0], int):
            p.where = "sfx cue %d" % (rest[0] + 1); rest = rest[1:]
        else: p.where = str(head)
        if rest: p.where += " field " + ".".join(str(x) for x in rest) if p.where.startswith(("shot ", "narration ", "sfx cue")) else "." + ".".join(str(x) for x in rest)

    # ---- small checkers
    def keys(self, obj, path, allowed, required=()):
        for k in obj:
            if k not in allowed and not k.startswith("_"):
                self.err(path + (k,), 'unknown field "%s".%s Allowed here: %s.' % (k, suggest(k, allowed), listing(allowed)))
        for k in required:
            if k not in obj: self.err(path, 'the field "%s" is missing.' % k)

    def one_of(self, value, path, kind, options, alias=None, what=None):
        if isinstance(value, str):
            v = value.strip().lower().replace("-", "_").replace(" ", "_")
            if alias and v in alias: v = alias[v]
            if v in options: return v
        self.err(path, 'unknown %s "%s".%s Known: %s.' % (what or kind, value, suggest(value, options), listing(options)))
        return None

    def number(self, value, path, lo, hi, what):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not (lo <= value <= hi):
            self.err(path, "%s must be a number from %g to %g, not %s." % (what, lo, hi, json.dumps(value))); return None
        return value

    def color(self, value, path, tables, what):
        if isinstance(value, str):
            if HEX_RE.match(value): return value.upper()
            v = value.strip().lower().replace(" ", "_").replace("-", "_")
            for t in tables:
                if v in VOCAB[t]: return VOCAB[t][v].upper()
        names = [n for t in tables for n in VOCAB[t]]
        self.err(path, 'unknown %s "%s".%s Use one of: %s, or a hex colour like "#EE6C5B".' % (what, value, suggest(value, names), listing(names)))
        return "#FF00FF"

    # ---- anchors
    def anchor(self, value, path, relative_ok=False):
        """-> dict(kind='time', t) | dict(kind='rel', dt) | dict(kind='word', sent, n, edge, offset, key) or None."""
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if value < 0: self.err(path, "a time cannot be negative."); return None
            return {"kind": "time", "t": float(value)}
        if isinstance(value, str):
            v = value.strip()
            if re.match(r"^@\d+(\.\d+)?$", v): return {"kind": "time", "t": float(v[1:])}
            if re.match(r"^\+\d+(\.\d+)?$", v):
                if relative_ok: return {"kind": "rel", "dt": float(v)}
                self.err(path, 'a relative time like "%s" is only allowed in a shot\'s "at".' % v); return None
            if v in ("start", "end"): return {"kind": "edge", "edge": v}
            m = ANCHOR_RE.match(v)
            if m:
                sid, ref, off = m.group(1), m.group(2), float(m.group(3) or 0)
                if sid not in self.sent_index:
                    self.err(path, 'the anchor "%s" names sentence %s, which is not in the narration.%s' % (v, sid, suggest(sid, self.sent_index))); return None
                words, si = self.sent_words[sid], self.sent_index[sid]
                n, edge = 1, "start"
                if ref is None: pass
                elif ref == "end": n, edge = len(words), "end"
                elif re.match(r"^-?\d+$", ref):
                    k = int(ref); n = k if k > 0 else len(words) + 1 + k
                    if k == 0 or not 1 <= n <= len(words):
                        self.err(path, 'the anchor "%s" asks for word %s of %s, which has %d words: %s' % (v, ref, sid, len(words), numbered(words))); return None
                else:
                    occ = 1; mm = re.match(r"^(.*)#(\d+)$", ref)
                    if mm: ref, occ = mm.group(1), int(mm.group(2))
                    hits = [i + 1 for i, w in enumerate(words) if clean(w) == clean(ref)]
                    if len(hits) < occ:
                        self.err(path, 'the anchor "%s": the word "%s" %s in %s. Its words are: %s' % (
                            v, ref, "is not" if not hits else "appears only %d time(s)" % len(hits), sid, numbered(words))); return None
                    n = hits[occ - 1]
                if abs(off) > 5: self.err(path, 'the anchor "%s" has an offset of more than 5 seconds.' % v); return None
                return {"kind": "word", "sid": sid, "sent": si, "n": n, "edge": edge, "offset": off, "key": (si, n, 1 if edge == "end" else 0, off)}
        self.err(path, 'cannot read the anchor %s. Write a sentence id ("S4"), a word in it ("S4:3" or "S4:door", "S4:end"), '
                       'optionally with seconds added ("S4:door+0.3"), or a time in seconds (12.5).' % json.dumps(value))
        return None


def numbered(words):
    return "  ".join("%d:%s" % (i + 1, w) for i, w in enumerate(words))


def anchor_text(value):
    return value if isinstance(value, str) else json.dumps(value)


# ============================================================ load = read + expand + default + check
def load(path, strict_id=True):
    """Read episodes/<id>.json and return the resolved episode. Raises EpisodeError listing every error.
    Warnings are returned in ep['warnings'] (list of text lines)."""
    raw, lines = read_json(path)
    R = _Resolver(raw, lines, path)
    ep = _resolve(R, raw, path, strict_id)
    _schema_pass(R, raw)
    for p in R.problems: R.locate(p)
    R.problems.sort(key=lambda p: (p.line or 0))
    errors = [p for p in R.problems if p.level == "error"]
    if errors: raise EpisodeError(R.problems, os.path.basename(path))
    ep["warnings"] = [str(p) for p in R.problems]
    return ep


def _schema_pass(R, raw):
    """Second net: the JSON Schema. Only reports what the checks above did not already pin down."""
    try: import jsonschema
    except ImportError: return
    schema = json.load(open(os.path.join(STUDIO, "episode.schema.json"), encoding="utf-8"))
    have = [p.path for p in R.problems if p.level == "error"]
    for e in sorted(jsonschema.Draft202012Validator(schema).iter_errors(raw), key=lambda e: list(map(str, e.absolute_path))):
        path = tuple(e.absolute_path)
        if any(path[:len(h)] == h or h[:len(path)] == path for h in have): continue
        best = jsonschema.exceptions.best_match([e]); msg = best.message
        if best.validator == "enum": continue                     # names are checked above, with capitals and hyphens forgiven
        R.err(tuple(best.absolute_path) or path, "does not fit the episode format (%s)." % (msg if len(msg) < 220 else msg[:220] + " ..."))
        have.append(path)


def _resolve(R, raw, path, strict_id):
    V = R.V
    if not isinstance(raw, dict): R.err((), "an episode file must be one { ... } block."); return {}
    R.keys(raw, (), ("meta", "voice", "narration", "cast", "shots", "music", "sfx"), ("meta", "narration", "cast", "shots"))
    ep = {"version": SPEC_VERSION, "file": os.path.relpath(os.path.abspath(path), ROOT)}

    # ---------------- meta
    m = raw.get("meta") if isinstance(raw.get("meta"), dict) else {}
    if "meta" in raw and not isinstance(raw["meta"], dict): R.err(("meta",), "must be a { ... } block.")
    R.keys(m, ("meta",), ("id", "title", "ai_tag", "series", "note"), ("id", "title") if "meta" in raw else ())
    stem = re.sub(r"\.json$", "", os.path.basename(path))
    eid = m.get("id", stem)
    if not isinstance(eid, str) or not re.match(r"^[a-z0-9_][a-z0-9_-]*$", eid): R.err(("meta", "id"), "the id may only use lower-case letters, digits, - and _ (it becomes file names).")
    elif strict_id and eid != stem: R.err(("meta", "id"), 'the id "%s" must equal the file name "%s" (without .json).' % (eid, stem))
    ep["id"] = eid if isinstance(eid, str) else stem
    ep["title"] = m.get("title") if isinstance(m.get("title"), str) else ""
    if "title" in m and (not isinstance(m["title"], str) or not m["title"].strip()): R.err(("meta", "title"), "the title must be a line of text.")
    ep["ai_tag"] = R.one_of(m.get("ai_tag", "intro"), ("meta", "ai_tag"), "ai_tag", VOCAB["ai_tag"], what="ai_tag mode") or "intro"
    ep["series"] = m.get("series") if isinstance(m.get("series"), str) else None

    # ---------------- voice
    v = raw.get("voice", {})
    if not isinstance(v, dict): R.err(("voice",), "must be a { ... } block."); v = {}
    R.keys(v, ("voice",), ("engine", "voice", "speed", "say", "lead", "tail", "gap", "model", "settings", "sent_text"))
    voice = {"engine": "house", "voice": "house", "speed": 1.0, "say": {}, "lead": LIM["lead_s"], "tail": LIM["tail_s"], "gap": None,
             "model": "eleven_v4", "settings": {}, "sent_text": None}
    for k in ("engine", "voice"):
        if k in v:
            if isinstance(v[k], str) and re.match(r"^[A-Za-z0-9_.\-]+$", v[k]): voice[k] = v[k]
            else: R.err(("voice", k), "must be a short name (letters, digits, _ - .).")
    for k, lo, hi in (("speed", 0.7, 1.4), ("lead", 0.0, 1.0), ("tail", 0.3, 3.0), ("gap", 0.0, 2.0)):
        if v.get(k) is not None:
            x = R.number(v[k], ("voice", k), lo, hi, "voice." + k)
            if x is not None: voice[k] = float(x)
    voice["say"] = _say(R, v.get("say", {}), ("voice", "say"))
    _eleven_voice(R, v, voice)
    ep["voice"] = voice

    # ---------------- narration
    narr = raw.get("narration", [])
    if not isinstance(narr, list) or not narr: R.err(("narration",), "must be a list with at least one sentence."); narr = []
    sentences = []
    for i, s in enumerate(narr):
        p = ("narration", i)
        if isinstance(s, str): s = {"text": s}
        if not isinstance(s, dict): R.err(p, 'must be text or a block like {"id": "S%d", "text": "..."}.' % (i + 1)); continue
        R.keys(s, p, ("id", "text", "pause_after", "emphasis", "say", "speed", "direction", "after", "paragraph_after"), ("text",))
        sid = s.get("id", "S%d" % (i + 1))
        if not isinstance(sid, str) or not SID_RE.match(sid): R.err(p + ("id",), 'a sentence id is S and a number, optionally one letter: "S7" or "S7a".'); sid = "S%d" % (i + 1)
        if sid in R.sent_index: R.err(p + ("id",), 'the id %s is used twice (also sentence %d). A sentence without an "id" gets S + its position.' % (sid, R.sent_index[sid] + 1)); continue
        text = s.get("text")
        if not isinstance(text, str) or not re.search(r"\w", text): R.err(p + ("text",), "a sentence needs words."); text = "..."
        if text.count("*") % 2: R.err(p + ("text",), "emphasis stars must come in pairs: *word*.")
        em_marked, pos = set(), 0
        for piece in re.split(r"(\*[^*]*\*)", text):                       # which word numbers sit inside *...*
            n_here = len([t for t in piece.replace("*", "").split() if re.search(r"\w", t)])
            if piece.startswith("*") and piece.endswith("*") and len(piece) > 1: em_marked.update(range(pos + 1, pos + n_here + 1))
            pos += n_here
        plain = re.sub(r"\s+", " ", text.replace("*", "")).strip()
        words = split_words(plain)
        emph = set(n for n in em_marked if 1 <= n <= len(words))
        for j, e in enumerate(s.get("emphasis", []) if isinstance(s.get("emphasis", []), list) else [s.get("emphasis")]):
            if isinstance(e, int) and not isinstance(e, bool) and 1 <= e <= len(words): emph.add(e)
            elif isinstance(e, str) and any(clean(w) == clean(e) for w in words): emph.update(k + 1 for k, w in enumerate(words) if clean(w) == clean(e))
            else: R.err(p + ("emphasis", j), 'emphasis %s is not a word of this sentence. Its words are: %s' % (json.dumps(e), numbered(words)))
        sent = {"index": len(sentences), "id": sid, "text": plain, "words": words, "emphasis": sorted(emph), "pause_after": None,
                "speed": 1.0, "say": _say(R, s.get("say", {}), p + ("say",))}
        if s.get("pause_after") is not None:
            x = R.number(s["pause_after"], p + ("pause_after",), 0.0, 3.0, "pause_after (seconds)")
            if x is not None: sent["pause_after"] = float(x)
        if s.get("speed") is not None:
            x = R.number(s["speed"], p + ("speed",), 0.7, 1.4, "speed")
            if x is not None: sent["speed"] = float(x)
        _eleven_sentence(R, s, sent, p, voice)
        if len(words) > 30: R.warn(p + ("text",), "%d words in one sentence. One sentence is one breath for the voice: split it." % len(words))
        R.sent_index[sid] = sent["index"]; R.sent_words[sid] = words
        sentences.append(sent)
    ep["narration"] = sentences
    ep["word_count"] = sum(len(s["words"]) for s in sentences)
    for k in voice["say"]:
        if not any(_say_key(w) in (k, k.lower()) or w == k for s in sentences for w in s["words"]):
            R.warn(("voice", "say", k), 'no word of the narration is written "%s", so this entry is never used.' % k)
    for s in sentences:
        for k in s["say"]:
            if not any(_say_key(w) in (k, k.lower()) or w == k for w in s["words"]):
                R.err(("narration", s["index"], "say", k), 'this sentence has no word written "%s". Its words are: %s' % (k, numbered(s["words"])))

    # ---------------- cast
    cast_raw = raw.get("cast", {})
    if not isinstance(cast_raw, dict) or not cast_raw: R.err(("cast",), 'must be a block of characters: {"me": {...}, "mom": {...}}.'); cast_raw = {}
    cast, top_cycle = {}, ["coral", "teal", "gold", "plum", "leaf", "rose", "navy", "brick"]
    for i, (cid, c) in enumerate(cast_raw.items()):
        p = ("cast", cid)
        if not ID_RE.match(cid) or cid in ("all", "cam", "none", "on", "over", "prev"): R.err(p, 'a character id is a short lower-case word (letters, digits, _), and not one of: all, cam, none, on, over, prev.'); continue
        if not isinstance(c, dict): R.err(p, "must be a { ... } block."); continue
        R.keys(c, p, ("name", "age", "skin", "hair", "outfit", "accessory", "costume", "height", "note"))
        ch = {"id": cid, "name": c.get("name") if isinstance(c.get("name"), str) else cid.replace("_", " ").title()}
        ch["age"] = R.one_of(c.get("age", "adult"), p + ("age",), "age", VOCAB["age"], what="age group") or "adult"
        ch["skin"] = R.color(c.get("skin", "tan"), p + ("skin",), ("skin",), "skin tone")
        style, hcol = "short", "brown"; h = c.get("hair", "short brown")
        if isinstance(h, dict):
            R.keys(h, p + ("hair",), ("style", "color")); style, hcol = h.get("style", style), h.get("color", hcol)
        else:
            parts = h.split() if isinstance(h, str) else h if isinstance(h, list) else None
            if parts is None or not 1 <= len(parts) <= 2 or not all(isinstance(x, str) for x in parts): R.err(p + ("hair",), 'write hair as "style colour", for example "bob auburn".'); parts = []
            for x in parts:
                if HEX_RE.match(x) or x.lower() in VOCAB["hair_color"]: hcol = x
                else: style = x
        ch["hair"] = {"style": R.one_of(style, p + ("hair",), "hair", V["hair"], what="hair style") or "short",
                      "color": R.color(hcol, p + ("hair",), ("hair_color", "palette"), "hair colour")}
        o = c.get("outfit", {}); names = ("top", "bottom", "shoes")
        if isinstance(o, str): o = o.split()
        if isinstance(o, list):
            if not 1 <= len(o) <= 3: R.err(p + ("outfit",), 'write outfit colours as "top bottom" or "top bottom shoes".'); o = []
            o = dict(zip(names, o))
        if not isinstance(o, dict): R.err(p + ("outfit",), 'write outfit colours as "top bottom", for example "coral navy".'); o = {}
        R.keys(o, p + ("outfit",), names)
        dflt = {"top": top_cycle[i % len(top_cycle)], "bottom": "navy", "shoes": "grey_dark"}
        ch["outfit"] = {k: R.color(o.get(k, dflt[k]), p + ("outfit", k), ("palette",), "colour") for k in names}
        acc = c.get("accessory", [])
        acc = [] if acc in (None, "none", "") else acc.split() if isinstance(acc, str) else acc
        if not isinstance(acc, list) or len(acc) > 2: R.err(p + ("accessory",), "give one accessory (two at most)."); acc = []
        ch["accessories"] = [a for a in (R.one_of(a, p + ("accessory",), "accessory", V["accessory"]) for a in acc) if a]
        ch["costume"] = R.one_of(c.get("costume", "tee"), p + ("costume",), "costume", V["costume"]) or "tee"
        ch["height"] = R.number(c.get("height", 1.0), p + ("height",), 0.8, 1.2, "height") or 1.0
        cast[cid] = ch
    ids = list(cast)
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            A, B = cast[ids[a]], cast[ids[b]]
            if A["hair"]["style"] == B["hair"]["style"] and A["accessories"] == B["accessories"] and A["age"] == B["age"]:
                R.warn(("cast", ids[b]), '"%s" and "%s" have the same age, hair style and accessory: they will have the same outline. Change one.' % (ids[a], ids[b]))
            elif A["outfit"]["top"] == B["outfit"]["top"]:
                R.warn(("cast", ids[b], "outfit"), '"%s" and "%s" wear the same top colour.' % (ids[a], ids[b]))
    ep["cast"] = cast

    # ---------------- shots
    shots_raw = raw.get("shots", [])
    if not isinstance(shots_raw, list) or not shots_raw: R.err(("shots",), "must be a list with at least one shot."); shots_raw = []
    shots, explicit, by_id, scene, loose_sfx, last_key = [], [], {}, {"set": None, "time": "day", "tint": "none"}, [], None
    for i, s in enumerate(shots_raw):
        p = ("shots", i)
        if not isinstance(s, dict): R.err(p, "a shot must be a { ... } block."); explicit.append({"cam": {}, "chars": {}, "props": {}}); continue
        if "at" in s: R.shot_at[i] = anchor_text(s["at"])
        R.keys(s, p, ("at", "id", "like", "set", "time", "tint", "cam", "chars", "props", "overlays", "fx", "transition", "sfx", "cap", "note"), ("at",))
        a = R.anchor(s["at"], p + ("at",), relative_ok=True) if "at" in s else None
        if a and a["kind"] == "edge": R.err(p + ("at",), '"start" and "end" are not allowed here; name a sentence.'); a = None
        if a and a["kind"] == "word":
            if last_key is not None and a["key"] <= last_key:
                R.err(p + ("at",), "this shot starts at or before the shot above it. Shots must be in the order they are seen.")
            last_key = a["key"]
        # --- what this shot says itself (before defaults), then what it copies with "like"
        mine = {"cam": _cam_fields(R, s.get("cam"), p + ("cam",)) if "cam" in s else {},
                "chars": {}, "props": {}}
        ch_raw = s.get("chars", {})
        if isinstance(ch_raw, str): ch_raw = {ch_raw: "neutral"}
        if isinstance(ch_raw, list): ch_raw = {c: "neutral" for c in ch_raw if isinstance(c, str)}
        if not isinstance(ch_raw, dict): R.err(p + ("chars",), 'must be a block like {"me": "sad"}.'); ch_raw = {}
        for cid, spec in ch_raw.items():
            if cid not in cast: R.err(p + ("chars", cid), 'there is no character "%s" in the cast.%s Cast: %s.' % (cid, suggest(cid, cast), listing(cast))); continue
            mine["chars"][cid] = None if spec is None else _char_fields(R, spec, p + ("chars", cid))
        pr_raw = s.get("props", {})
        if isinstance(pr_raw, list):
            R.err(p + ("props",), 'must be a block with a name for each prop: {"sign": "SPEED LIMIT 12"} or {"door": {"state": "open"}}.'); pr_raw = {}
        if not isinstance(pr_raw, dict): R.err(p + ("props",), 'must be a block like {"sign": "SPEED LIMIT 12"}.'); pr_raw = {}
        for pid, spec in pr_raw.items():
            if not ID_RE.match(pid): R.err(p + ("props", pid), "a prop name is a short lower-case word."); continue
            if pid in cast: R.err(p + ("props", pid), 'a prop cannot have the same name as the character "%s".' % pid); continue
            mine["props"][pid] = None if spec is None else _prop_fields(R, spec, p + ("props", pid))
        base = {"cam": {}, "chars": {}, "props": {}}
        if "like" in s:
            ref = s["like"]; j = None
            if ref == "prev": j = i - 1
            elif isinstance(ref, str) and ref in by_id: j = by_id[ref]
            if j is None or j < 0 or j >= len(explicit): R.err(p + ("like",), '"like" must be "prev" or the "id" of a shot above this one.%s' % suggest(ref, by_id))
            else: base = copy.deepcopy(explicit[j])
        full = {"cam": dict(base["cam"], **mine["cam"]), "chars": {}, "props": {}}
        if "frame" in mine["cam"] and "move" not in mine["cam"]: full["cam"].pop("move", None)
        if "cam" in s and "tilt" not in mine["cam"]: full["cam"].pop("tilt", None)
        for kind in ("chars", "props"):
            merged = {k: dict(v) for k, v in base[kind].items()}
            for k, v in mine[kind].items():
                if v is None: merged.pop(k, None)
                else: merged[k] = dict(merged.get(k, {}), **v)
            full[kind] = merged
        explicit.append({"cam": dict(full["cam"]), "chars": {k: {f: x for f, x in v.items() if f not in ("actions", "talk")} for k, v in full["chars"].items()},
                         "props": copy.deepcopy(full["props"])})
        if isinstance(s.get("id"), str) and ID_RE.match(s["id"]):
            if s["id"] in by_id: R.err(p + ("id",), 'the shot id "%s" is used twice.' % s["id"])
            by_id[s["id"]] = i
        elif "id" in s: R.err(p + ("id",), "a shot id is a short lower-case word.")
        # --- the scene carries over: set, time of day, tint
        if "set" in s:
            st = s["set"]; opts = {}
            if isinstance(st, dict): opts = {k: v for k, v in st.items() if k != "name"}; st = st.get("name")
            name = R.one_of(st, p + ("set",), "set", V["set"])
            if name: scene["set"] = dict(opts, name=name)
        elif scene["set"] is None: R.err(p + ("set",), 'the first shot needs a "set". Sets: %s.' % listing(V["set"]))
        if "time" in s: scene["time"] = R.one_of(s["time"], p + ("time",), "time", VOCAB["time"], what="time of day") or scene["time"]
        if "tint" in s: scene["tint"] = R.one_of(s["tint"], p + ("tint",), "tint", VOCAB["tint"]) or scene["tint"]
        shot = {"index": i, "n": i + 1, "id": s.get("id") if isinstance(s.get("id"), str) else None, "at": anchor_text(s.get("at")), "_anchor": a,
                "set": dict(scene["set"] or {"name": "void"}), "time": scene["time"], "tint": scene["tint"]}
        # --- characters: layout, facing, defaults
        order = list(full["chars"]); n = len(order)
        slots = {1: [0], 2: [-28, 28], 3: [-50, 0, 50], 4: [-75, -25, 25, 75]}.get(n) or [round(-80 + 160 * k / max(1, n - 1)) for k in range(n)]
        chars = []
        for k, cid in enumerate(order):
            f = full["chars"][cid]
            c = {"id": cid, "expr": f.get("expr", "neutral"), "mods": sorted(f.get("mods", [])), "pose": f.get("pose"), "x": f.get("x", slots[k]),
                 "depth": f.get("depth", "mid"), "face": f.get("face"), "look": f.get("look"), "holds": f.get("holds"),
                 "talk": bool(f.get("talk", False)), "scale": f.get("scale", 1.0), "actions": f.get("actions", [])}
            chars.append(c)
        for c in chars:
            others = [o["x"] for o in chars if o is not c]
            if c["face"] is None:
                mean = sum(others) / len(others) if others else c["x"]
                c["face"] = "front" if abs(mean - c["x"]) < 1 else ("right" if mean > c["x"] else "left")
            if c["look"] is not None and c["look"] not in ("left", "right", "up", "down", "camera") and c["look"] not in full["chars"] and c["look"] not in full["props"]:
                R.err(p + ("chars", c["id"], "look"), '"%s" is not a direction (left, right, up, down, camera) nor a character or prop of this shot.' % c["look"]); c["look"] = None
        # --- props: type, text, place
        props = []
        for pid, f in full["props"].items():
            pp = p + ("props", pid)
            ptype = f.get("type", pid)
            if ptype not in V["prop"]:
                R.err(pp, ('unknown prop type "%s".%s ' % (ptype, suggest(ptype, V["prop"]))) + ('Give it a "type", or draw it in %s.assets.js. Prop types: %s.' % (ep["id"], listing(V["prop"]))))
                continue
            core = VOCAB["prop"]["core"].get(ptype)
            text = f.get("text", "")
            if core is not None:
                if text and core["text"] == 0: R.err(pp + ("text",), 'the prop type "%s" cannot show text.' % ptype)
                elif len(text.replace("\n", " ")) > core["text"] > 0: R.err(pp + ("text",), 'the text is %d characters; a "%s" holds %d at most. Shorten it: text on a prop has to be read in about a second.' % (len(text), ptype, core["text"]))
                if f.get("state") and core["states"] and f["state"] not in core["states"]: R.err(pp + ("state",), 'a "%s" has no state "%s". States: %s.' % (ptype, f["state"], listing(core["states"])))
                if f.get("state") and not core["states"]: R.err(pp + ("state",), 'a "%s" has no states.' % ptype)
            elif len(text) > 90: R.err(pp + ("text",), "prop text is limited to 90 characters.")
            holder = next((c["id"] for c in chars if c["holds"] == pid), None)
            slot = "held" if holder else f.get("slot") or (core["slot"] if core and core["slot"] != "held" else "floor")
            x = f.get("x")
            if x is None and not holder:
                taken = [c["x"] for c in chars] + [q["x"] for q in props if q["slot"] == slot]
                x = 0 if slot == "wall" and not props else next((cx for cx in (0, 45, -45, 75, -75, 100, -100) if all(abs(cx - t) >= (25 if slot != "wall" else 40) for t in taken)), 0)
            props.append({"id": pid, "type": ptype, "text": text, "state": f.get("state") or (core["states"][0] if core and core["states"] else None), "slot": slot, "x": x, "y": f.get("y"),
                          "scale": f.get("scale", 1.0), "held_by": holder})
        prop_ids = {q["id"] for q in props}
        for c in chars:                                                      # a held prop may be named by type only: make it
            h = c["holds"]
            if h and h not in prop_ids:
                if h in V["prop"]:
                    st0 = VOCAB["prop"]["core"].get(h, {}).get("states") or [None]
                    props.append({"id": h, "type": h, "text": "", "state": st0[0], "slot": "held", "x": None, "y": None, "scale": 1.0, "held_by": c["id"]}); prop_ids.add(h)
                else: R.err(p + ("chars", c["id"]), 'holds "%s": that is neither a prop of this shot nor a prop type.%s' % (h, suggest(h, V["prop"]))); c["holds"] = None
            if c["pose"] is None: c["pose"] = "hold" if c["holds"] else "stand"
        shot["chars"], shot["props"] = chars, props
        # --- camera
        cam = dict(full["cam"]); talkers = [c["id"] for c in chars if c["talk"]]
        frame = cam.get("frame") or ("cu" if n == 1 else "medium" if n > 1 else "insert" if props else "wide")
        on = cam.get("on")
        if on is None:
            on = (props[0]["id"] if props else None) if frame == "insert" else "all" if frame in ("medium", "wide") and n > 1 else (talkers or order or [None])[0]
            if on is None and props: on = props[0]["id"]
        elif on != "all" and on not in full["chars"] and on not in prop_ids:
            R.err(p + ("cam",), 'the camera is "on %s", but this shot has no character or prop with that name. In this shot: %s.' % (on, listing(list(order) + sorted(prop_ids)) or "nothing")); on = None
        over = cam.get("over")
        if frame == "ots":
            if over is None: over = next((c for c in order if c != on), None)
            if over is None or over not in full["chars"] or on not in full["chars"] or over == on:
                R.err(p + ("cam",), 'an over-the-shoulder shot needs two characters in "chars": the one we look at ("on") and the one whose shoulder we look over ("over").')
        elif over is not None: R.err(p + ("cam",), '"over" only goes with the framing "ots".')
        if frame == "insert" and not props: R.err(p + ("cam",), 'a prop insert needs a prop in "props".')
        if frame in ("ecu", "cu") and n == 0 and not props: R.err(p + ("cam",), "a close-up needs a character or a prop to look at.")
        shot["cam"] = {"frame": frame, "move": cam.get("move", "drift"), "on": on, "over": over if frame == "ots" else None, "tilt": cam.get("tilt", 0)}
        # --- overlays, effects, transition, captions, shot sound
        targets = set(order) | prop_ids
        shot["overlays"] = _overlays(R, s.get("overlays", []), p + ("overlays",), targets, order)
        shot["fx"] = _fx(R, s.get("fx", []), p + ("fx",), targets, V)
        shot["transition"] = R.one_of(s.get("transition", "cut"), p + ("transition",), "transition", VOCAB["transition"]) or "cut"
        shot["cap"] = R.one_of(s.get("cap", "auto"), p + ("cap",), "cap", VOCAB["cap"], what="caption place") or "auto"
        for j, x in enumerate(s["sfx"] if isinstance(s.get("sfx"), list) else [s["sfx"]] if "sfx" in s else []):
            cue = _sfx_cue(R, x, p + ("sfx", j) if isinstance(s.get("sfx"), list) else p + ("sfx",), V, default_at=s.get("at"), relative_ok=True)
            if cue: cue["shot"] = i; loose_sfx.append(cue)
        if not chars and not props and frame != "wide": R.warn(p, "nothing to look at: no characters and no props.")
        if shots:
            q = shots[-1]; same = lambda k: [c[k] for c in q["chars"]] == [c[k] for c in chars]
            if (q["set"]["name"] == shot["set"]["name"] and q["cam"]["frame"] == frame and q["cam"]["on"] == on and same("id") and same("expr") and same("pose")
                    and [x["id"] for x in q["props"]] == [x["id"] for x in props] and [x["text"] for x in q["props"]] == [x["text"] for x in props]):
                R.warn(p, "this is the same picture as the shot before (same place, framing, people, faces). Every cut must show something new: change the framing, the face or the subject.")
        shots.append(shot)
    ep["shots"] = shots

    # ---------------- music
    mu = raw.get("music", {})
    if isinstance(mu, str): mu = {"sections": [{"at": "start", "mood": mu}]}
    if mu is None: mu = {"sections": [{"at": "start", "mood": "none"}]}
    if not isinstance(mu, dict): R.err(("music",), 'must be a mood name or a { ... } block.'); mu = {}
    R.keys(mu, ("music",), ("tempo", "key", "seed", "level", "sections", "cues", "mood"))
    music = {"tempo": None, "key": None, "seed": int(hashlib.sha1(ep["id"].encode()).hexdigest()[:6], 16) % 100000, "level": 0.0, "sections": [], "cues": []}
    if mu.get("tempo") is not None: music["tempo"] = R.number(mu["tempo"], ("music", "tempo"), 50, 180, "tempo (beats per minute)")
    if mu.get("key") is not None:
        if isinstance(mu["key"], str) and re.match(r"^[A-G](#|b)?m?$", mu["key"]): music["key"] = mu["key"]
        else: R.err(("music", "key"), 'a key looks like "D", "F#" or "Am".')
    if mu.get("seed") is not None: music["seed"] = int(R.number(mu["seed"], ("music", "seed"), 0, 10 ** 9, "seed") or 0)
    if mu.get("level") is not None: music["level"] = float(R.number(mu["level"], ("music", "level"), -12, 6, "level (dB)") or 0)
    secs = mu.get("sections")
    if secs is None: secs = [{"at": "start", "mood": mu.get("mood", "warm")}]
    if "music" not in raw: R.warn(("music",), 'no "music" block: using the mood "warm" for the whole clip.')
    for kind, items, vocab, alias in (("sections", secs, VOCAB["mood"], None), ("cues", mu.get("cues", []), VOCAB["cue"], VOCAB["cue_alias"])):
        field = "mood" if kind == "sections" else "cue"
        if not isinstance(items, list): R.err(("music", kind), "must be a list."); items = []
        for j, it in enumerate(items):
            p = ("music", kind, j)
            if isinstance(it, list) and len(it) == 2: it = {"at": it[0], field: it[1]}
            if not isinstance(it, dict): R.err(p, 'write {"at": "S12", "%s": "..."} or the short form ["S12", "..."].' % field); continue
            R.keys(it, p, ("at", field, "note"), ("at", field))
            a = R.anchor(it.get("at"), p + ("at",)) if "at" in it else None
            val = R.one_of(it.get(field), p + (field,), field, vocab, alias) if field in it else None
            if a and val: music[kind].append({"at": anchor_text(it["at"]), "_anchor": a, field: val})
    if not music["sections"] or (music["sections"][0]["_anchor"].get("edge") != "start" and music["sections"][0]["_anchor"].get("key", (1,))[:2] != (0, 1) and music["sections"][0]["_anchor"].get("t") != 0):
        if music["sections"]: R.warn(("music", "sections", 0), "the first music section does not start at the first sentence: the clip opens without music.")
    ep["music"] = music

    # ---------------- sound effects
    sfx = []
    items = raw.get("sfx", [])
    if not isinstance(items, list): R.err(("sfx",), "must be a list."); items = []
    for j, x in enumerate(items):
        cue = _sfx_cue(R, x, ("sfx", j), V)
        if cue: cue["shot"] = None; sfx.append(cue)
    ep["sfx"] = sfx + loose_sfx

    # ---------------- sizes (warnings only: a demo may be short)
    nw, ns = ep["word_count"], len(shots)
    if nw and not LIM["words_min"] <= nw <= LIM["words_max"]: R.warn(("narration",), "%d spoken words. A full episode has %d to %d (ignore this for a demo)." % (nw, LIM["words_min"], LIM["words_max"]))
    if ns and not LIM["shots_min"] <= ns <= LIM["shots_max"]: R.warn(("shots",), "%d shots. A full episode has %d to %d (ignore this for a demo)." % (ns, LIM["shots_min"], LIM["shots_max"]))
    return ep


PUNCT = ".,!?;:\"'\u201c\u201d\u2018\u2019()[]\u2026\u2014\u2013"


def _say_key(word):
    return word.strip(PUNCT)


def spoken_words(ep, sentence):
    """What the voice should SAY for each written word of a sentence (same length as sentence['words']).
    A "say" entry replaces the word but keeps the punctuation around it. The sentence's own "say" wins over voice.say.
    The elevenlabs engine reads the written words (say is ignored there)."""
    if ep["voice"].get("engine") == "elevenlabs": return list(sentence["words"])
    out = []
    for w in sentence["words"]:
        core = _say_key(w); rep = None
        for table in (sentence.get("say") or {}, ep["voice"].get("say") or {}):
            low = {k.lower(): v for k, v in table.items()}
            rep = table.get(w) or table.get(core) or low.get(core.lower())
            if rep: break
        out.append(w.replace(core, rep, 1) if rep and core else (rep or w))
    return out


ELEVEN_TAG_RE = re.compile(r"^[A-Za-z](?:[A-Za-z ,'\-]{0,38}[A-Za-z])?$")
ELEVEN_SETTINGS = {"stability": (0.0, 1.0), "similarity_boost": (0.0, 1.0), "style": (0.0, 1.0), "speed": (0.7, 1.2)}


def eleven_tag(value):
    """'excited' or '[excited]' -> 'excited' (None when it is not a plain tag). The text sent has the brackets."""
    if not isinstance(value, str): return None
    t = value.strip()
    if t.startswith("[") and t.endswith("]"): t = t[1:-1].strip()
    t = re.sub(r"\s+", " ", t)
    return t if ELEVEN_TAG_RE.match(t) else None


def _eleven_voice(R, v, voice):
    """The ElevenLabs fields of the voice block: model, settings, sent_text (STUDIO_SPEC.md 5.3)."""
    if "model" in v:
        if isinstance(v["model"], str) and re.match(r"^[A-Za-z0-9_.\-]+$", v["model"]): voice["model"] = v["model"]
        else: R.err(("voice", "model"), 'voice.model must be a model name like "eleven_v4".')
    st = v.get("settings", {})
    if not isinstance(st, dict): R.err(("voice", "settings"), "voice.settings must be a { ... } block like {\"stability\": 0.5}."); st = {}
    for k, x in st.items():
        if k == "use_speaker_boost":
            if isinstance(x, bool): voice["settings"][k] = x
            else: R.err(("voice", "settings", k), "voice.settings.use_speaker_boost must be true or false.")
        elif k in ELEVEN_SETTINGS:
            y = R.number(x, ("voice", "settings", k), ELEVEN_SETTINGS[k][0], ELEVEN_SETTINGS[k][1], "voice.settings." + k)
            if y is not None: voice["settings"][k] = float(y)
        else: R.err(("voice", "settings", k), 'unknown voice setting "%s". Allowed: %s, use_speaker_boost.' % (k, ", ".join(ELEVEN_SETTINGS)))
    if v.get("sent_text") is not None:
        if isinstance(v["sent_text"], str) and v["sent_text"].strip(): voice["sent_text"] = v["sent_text"]
        else: R.err(("voice", "sent_text"), "voice.sent_text must be the path of a text file (relative to the product folder).")
    if voice["engine"] == "elevenlabs":
        if voice["voice"] in ("house", "") or not re.match(r"^[A-Za-z0-9]{10,40}$", voice["voice"]):
            R.err(("voice", "voice"), 'with engine "elevenlabs", voice.voice must be the ElevenLabs voice id (about 20 letters and digits), not "%s".' % voice["voice"])
        if voice.get("gap") is not None: R.warn(("voice", "gap"), "voice.gap is ignored by the elevenlabs engine: the whole narration is one request and the pauses are the voice's own (use tags such as [pause]).")
    else:
        for k in ("model", "settings", "sent_text"):
            if k in v: R.warn(("voice", k), 'voice.%s is only used by the "elevenlabs" engine.' % k)


def _eleven_sentence(R, s, sent, p, voice):
    """direction / after / paragraph_after of one narration entry. Every message names the sentence."""
    sent["direction"] = sent["after"] = None; sent["paragraph_after"] = False
    label = 'sentence %s ("%s")' % (sent["id"], sent["text"][:28] + ("..." if len(sent["text"]) > 28 else ""))
    for k in ("direction", "after"):
        if s.get(k) is None: continue
        t = eleven_tag(s[k])
        if t is None:
            R.err(p + (k,), '%s: %s %s is not a plain tag. Write it as words like "excited" or "quiet, hollow" (letters, spaces, comma, hyphen, at most 40 characters); the square brackets are added for you.' % (label, k, json.dumps(s[k])))
        else: sent[k] = t
    if s.get("paragraph_after") is not None:
        if isinstance(s["paragraph_after"], bool): sent["paragraph_after"] = s["paragraph_after"]
        else: R.err(p + ("paragraph_after",), "%s: paragraph_after must be true or false." % label)
    if voice["engine"] == "elevenlabs":
        if re.search(r"[\[\]]", sent["text"]):
            R.err(p + ("text",), "%s: the text has square brackets. With the elevenlabs engine brackets mean a direction: put it in the sentence's direction or after field." % label)
        for k in ("pause_after", "speed"):
            if s.get(k) is not None: R.warn(p + (k,), "%s: %s is ignored by the elevenlabs engine (one request for the whole narration). Use after: \"pause\" or paragraph_after instead." % (label, k))
        if s.get("say"): R.warn(p + ("say",), "%s: say is ignored by the elevenlabs engine: it reads the written words." % label)
    else:
        for k in ("direction", "after", "paragraph_after"):
            if s.get(k): R.warn(p + (k,), '%s: %s is only used by the "elevenlabs" engine.' % (label, k))


def _say(R, raw, path):
    if not isinstance(raw, dict): R.err(path, 'must be a block like {"$20": "twenty dollars"}: the word as written, then how to say it.'); return {}
    for k, v in raw.items():
        if not isinstance(v, str) or not v.strip(): R.err(path + (k,), "the spoken form must be text.")
        if len(k.split()) != 1: R.err(path + (k,), "the left side must be ONE word exactly as written in the narration (no spaces).")
    return {k: v for k, v in raw.items() if isinstance(v, str)}


def _cam_fields(R, raw, path):
    out = {}
    if isinstance(raw, str):
        toks = raw.replace(",", " ").split(); k = 0
        while k < len(toks):
            t = toks[k].lower().replace("-", "_")
            if t in ("on", "over"):
                if k + 1 >= len(toks): R.err(path, '"%s" must be followed by a character or prop name.' % t); break
                out[t] = toks[k + 1]; k += 2; continue
            mt = re.match(r"^tilt:(-?\d+(?:\.\d+)?)$", t)
            if mt: out["tilt"] = float(mt.group(1))
            elif VOCAB["framing_alias"].get(t, t) in VOCAB["framing"]: out["frame"] = VOCAB["framing_alias"].get(t, t)
            elif VOCAB["move_alias"].get(t, t) in VOCAB["move"]: out["move"] = VOCAB["move_alias"].get(t, t)
            else:
                opts = list(VOCAB["framing"]) + VOCAB["move"]
                R.err(path, 'unknown camera word "%s".%s Framings: %s. Moves: %s. Then optionally: on <name>, over <name>, tilt:<degrees>.' % (toks[k], suggest(t, opts), listing(VOCAB["framing"]), listing(VOCAB["move"])))
            k += 1
    elif isinstance(raw, dict):
        R.keys(raw, path, ("frame", "move", "on", "over", "tilt"))
        if "frame" in raw: out["frame"] = R.one_of(raw["frame"], path + ("frame",), "framing", VOCAB["framing"], VOCAB["framing_alias"])
        if "move" in raw: out["move"] = R.one_of(raw["move"], path + ("move",), "move", VOCAB["move"], VOCAB["move_alias"], what="camera move")
        for k in ("on", "over"):
            if raw.get(k) is not None:
                if isinstance(raw[k], str): out[k] = raw[k]
                else: R.err(path + (k,), "must be a character or prop name.")
        if "tilt" in raw: out["tilt"] = raw["tilt"]
    else: R.err(path, 'write the camera as words, for example "cu push on mom", or as a block {"frame": "cu", "move": "push", "on": "mom"}.')
    if "tilt" in out and R.number(out["tilt"], path, -12, 12, "tilt (degrees)") is None: out.pop("tilt")
    return {k: v for k, v in out.items() if v is not None}


def _char_fields(R, raw, path):
    """Only the fields that were written. Defaults are added later, after "like" has been merged in."""
    out = {}
    def expr(text, p):
        parts = [x for x in str(text).lower().replace(" ", "").split("+") if x]
        if not parts: return
        e = VOCAB["expr_alias"].get(parts[0], parts[0])
        if e in VOCAB["expr"]: out["expr"] = e
        else: R.err(p, 'unknown expression "%s".%s Expressions: %s.' % (parts[0], suggest(parts[0], VOCAB["expr"]), listing(VOCAB["expr"])))
        for mname in parts[1:]:
            if mname in VOCAB["expr_mod"]: out.setdefault("mods", []).append(mname)
            else: R.err(p, 'unknown face extra "+%s".%s Extras: %s.' % (mname, suggest(mname, VOCAB["expr_mod"]), listing(VOCAB["expr_mod"])))
    def pos(v, p):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            if R.number(v, p, -200, 200, "a position") is not None: out["x"] = v
        else:
            name = R.one_of(v, p, "position", VOCAB["position"], VOCAB["position_alias"])
            if name: out["x"] = VOCAB["position"][name]
    def action(v, p):
        for a in (v if isinstance(v, list) else [v]):
            at = None
            if isinstance(a, dict):
                R.keys(a, p, ("do", "at"), ("do",)); at = a.get("at"); a = a.get("do")
            if isinstance(a, str) and "@" in a: a, at = a.split("@", 1)
            name = R.one_of(a, p, "action", VOCAB["action"])
            anc = R.anchor(at, p) if at is not None else None
            if name: out.setdefault("actions", []).append({"do": name, "at": anchor_text(at) if at is not None else None, "_anchor": anc})
    if isinstance(raw, str):
        for tok in raw.replace(",", " ").split():
            t = tok.lower()
            if ":" in t and t.split(":", 1)[0] in ("holds", "looks", "x", "scale"):
                k, val = tok.split(":", 1); k = k.lower()
                if k == "holds": out["holds"] = val
                elif k == "looks": out["look"] = val
                else:
                    try: num = float(val)
                    except ValueError: R.err(path, '"%s" needs a number after the colon.' % tok); continue
                    if k == "x": pos(num, path)
                    elif R.number(num, path, 0.3, 2.0, "scale") is not None: out["scale"] = num
                continue
            base = t.split("@", 1)[0].split("+", 1)[0]
            cls = TOKENS.get(base)
            if cls == "expr": expr(t, path)
            elif cls == "mod":
                for mname in t.split("+"):
                    if mname in VOCAB["expr_mod"]: out.setdefault("mods", []).append(mname)
                    else: R.err(path, 'unknown face extra "%s".' % mname)
            elif cls == "pose": out["pose"] = t
            elif cls == "action": action(tok.split("@", 1)[0].lower() + ("@" + tok.split("@", 1)[1] if "@" in tok else ""), path)
            elif cls == "pos": out["x"] = VOCAB["position"][VOCAB["position_alias"].get(t, t)]
            elif cls == "face": out["face"] = VOCAB["face_token"][t]
            elif cls == "depth": out["depth"] = t
            elif cls == "flag": out["talk"] = True
            else:
                R.err(path, 'unknown word "%s".%s A character line is made of: an expression (%s ...), then any of: a pose (%s ...), a place (%s), '
                            'faces_left / faces_right / front / back_view, an action (%s ...), talk, holds:<prop>, looks:<name>. '
                            'Run "python3 -m studio.episode vocab" for the full lists.' % (
                                tok, suggest(base, TOKENS), ", ".join(VOCAB["expr"][:6]), ", ".join(VOCAB["pose"][:5]), ", ".join(VOCAB["position"]), ", ".join(VOCAB["action"][:5])))
    elif isinstance(raw, dict):
        R.keys(raw, path, ("expr", "pose", "pos", "face", "depth", "action", "holds", "talk", "look", "scale", "note"))
        if "expr" in raw: expr(raw["expr"], path + ("expr",))
        if "pose" in raw: out["pose"] = R.one_of(raw["pose"], path + ("pose",), "pose", VOCAB["pose"])
        if "pos" in raw: pos(raw["pos"], path + ("pos",))
        if "face" in raw: out["face"] = R.one_of(raw["face"], path + ("face",), "face", VOCAB["face"], {"faces_left": "left", "faces_right": "right", "back_view": "back"}, what="facing")
        if "depth" in raw: out["depth"] = R.one_of(raw["depth"], path + ("depth",), "depth", VOCAB["depth"])
        if "action" in raw: action(raw["action"], path + ("action",))
        for k, name in (("holds", "holds"), ("look", "look")):
            if raw.get(k) is not None:
                if isinstance(raw[k], str): out[name] = raw[k]
                else: R.err(path + (k,), "must be a name.")
        if "talk" in raw:
            if isinstance(raw["talk"], bool): out["talk"] = raw["talk"]
            else: R.err(path + ("talk",), "must be true or false.")
        if "scale" in raw and R.number(raw["scale"], path + ("scale",), 0.3, 2.0, "scale") is not None: out["scale"] = raw["scale"]
    else: R.err(path, 'write a character as words ("shock arms_up left") or as a block {"expr": "shock", "pose": "arms_up", "pos": "left"}.')
    return {k: v for k, v in out.items() if v is not None}


def _prop_fields(R, raw, path):
    out = {}
    if isinstance(raw, str): return {"text": raw}
    if not isinstance(raw, dict): R.err(path, 'write a prop as its text ("SPEED LIMIT 12") or as a block {"type": "sign", "text": "...", "pos": "right"}.'); return out
    R.keys(raw, path, ("type", "text", "pos", "state", "scale", "slot", "note"))
    if "type" in raw:
        if isinstance(raw["type"], str): out["type"] = raw["type"].strip().lower()
        else: R.err(path + ("type",), "must be a prop type name.")
    if "text" in raw:
        if isinstance(raw["text"], str): out["text"] = raw["text"]
        else: R.err(path + ("text",), "must be text (put numbers in quotes).")
    if "state" in raw:
        if isinstance(raw["state"], str) and ID_RE.match(raw["state"]): out["state"] = raw["state"]
        else: R.err(path + ("state",), "must be a short lower-case word.")
    if "slot" in raw: out["slot"] = R.one_of(raw["slot"], path + ("slot",), "slot", VOCAB["prop_slot"])
    if "scale" in raw and R.number(raw["scale"], path + ("scale",), 0.2, 4.0, "scale") is not None: out["scale"] = raw["scale"]
    if "pos" in raw:
        v = raw["pos"]
        if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            if R.number(v[0], path + ("pos",), -200, 200, "x") is not None and R.number(v[1], path + ("pos",), 0, 250, "height above the floor") is not None: out["x"], out["y"] = v
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            if R.number(v, path + ("pos",), -200, 200, "x") is not None: out["x"] = v
        else:
            name = R.one_of(v, path + ("pos",), "position", VOCAB["position"], VOCAB["position_alias"])
            if name: out["x"] = VOCAB["position"][name]
    return {k: v for k, v in out.items() if v is not None}


def _overlays(R, raw, path, targets, order):
    out = []
    if isinstance(raw, dict): raw = [raw]
    if not isinstance(raw, list): R.err(path, "must be a list."); return out
    for j, o in enumerate(raw):
        p = path + (j,)
        if not isinstance(o, dict): R.err(p, 'write an overlay as a block, for example {"label": "1 in 2", "on": "me"}.'); continue
        kinds = [k for k in VOCAB["overlay"] if k in o]
        typ = o.get("type") if "type" in o else kinds[0] if len(kinds) == 1 else None
        if typ not in VOCAB["overlay"] or len(kinds) > 1 or (kinds and kinds[0] != typ):
            R.err(p, 'an overlay is exactly one of: {"label": "text", "on": "<name>"}, {"words": "BIG TEXT"}, {"counter": [from, to]}, {"meter": [from, to]}. '
                     'A counter or meter can have a "title".'); continue
        val = o.get(typ, o.get("text") if typ in ("label", "words") else [o.get("from"), o.get("to")])
        R.keys(o, p, ("type", typ, "text", "from", "to", "on", "at", "until", "style", "pos", "color", "prefix", "suffix", "decimals", "title", "note"))
        ov = {"type": typ, "on": None, "at": None, "until": None, "_at": None, "_until": None}
        if typ in ("label", "words"):
            limit = VOCAB["overlay"][typ]["max_chars"]
            if not isinstance(val, str) or not val.strip(): R.err(p, 'the %s needs text.' % typ); continue
            if len(val) > limit: R.err(p, 'the text is %d characters; a %s holds %d at most.' % (len(val), typ, limit))
            ov["text"] = val
        else:
            lo, hi = (0, 1) if typ == "meter" else (-10 ** 12, 10 ** 12)
            if not (isinstance(val, list) and len(val) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and lo <= x <= hi for x in val)):
                R.err(p, 'a %s needs two numbers [from, to]%s.' % (typ, " between 0 and 1" if typ == "meter" else "")); continue
            ov["from"], ov["to"] = val
            ov["title"] = o.get("title", "") if isinstance(o.get("title", ""), str) else ""
            if len(ov["title"]) > 14: R.err(p + ("title",), "the title is limited to 14 characters.")
        if typ == "counter":
            ov["prefix"], ov["suffix"] = str(o.get("prefix", "")), str(o.get("suffix", ""))
            ov["decimals"] = int(R.number(o.get("decimals", 0), p + ("decimals",), 0, 2, "decimals") or 0)
        if typ == "words":
            ov["style"] = R.one_of(o.get("style", "title"), p + ("style",), "style", VOCAB["overlay"]["words"]["styles"], what="words style") or "title"
            ov["pos"] = R.one_of(o.get("pos", "top"), p + ("pos",), "pos", ("top", "center"), what="place") or "top"
        if typ in ("label", "meter", "counter"): ov["color"] = R.color(o.get("color", "cream" if typ == "label" else "gold" if typ == "counter" else "coral"), p + ("color",), ("palette",), "colour")
        on = o.get("on", order[0] if typ == "label" and order else None)
        if on is not None and on not in targets: R.err(p + ("on",), '"%s" is not a character or prop of this shot. In this shot: %s.' % (on, listing(targets) or "nothing")); on = None
        if typ == "label" and on is None: R.err(p, 'a label floats over something: add "on": "<character or prop>".')
        ov["on"] = on
        for k in ("at", "until"):
            if o.get(k) is not None: ov[k] = anchor_text(o[k]); ov["_" + k] = R.anchor(o[k], p + (k,), relative_ok=True)
        out.append(ov)
    return out


def _fx(R, raw, path, targets, V):
    out = []
    if isinstance(raw, (str, dict)): raw = [raw]
    if not isinstance(raw, list): R.err(path, "must be an effect name or a list of them."); return out
    for j, f in enumerate(raw):
        p = path + (j,) if len(raw) > 1 else path
        if isinstance(f, str):
            toks = f.split(); f = {"type": toks[0]}
            if len(toks) == 3 and toks[1] == "on": f["on"] = toks[2]
            elif len(toks) != 1: R.err(p, 'write an effect as "rain", "glow on <name>" or a block {"type": "glow", "on": "jar", "color": "gold"}.'); continue
        if not isinstance(f, dict): R.err(p, 'write an effect as "rain" or a block {"type": "glow", "on": "jar"}.'); continue
        R.keys(f, p, ("type", "on", "color", "strength", "at", "until", "note"), ("type",))
        name = R.one_of(f.get("type"), p, "effect", V["effect"]) if "type" in f else None
        if not name: continue
        fx = {"type": name, "on": f.get("on"), "color": None, "strength": 1.0, "at": None, "until": None, "_at": None, "_until": None}
        if fx["on"] is not None and fx["on"] not in targets: R.err(p, 'the effect is "on %s", which is not a character or prop of this shot.' % fx["on"]); fx["on"] = None
        if f.get("color") is not None: fx["color"] = R.color(f["color"], p + ("color",), ("palette",), "colour")
        if f.get("strength") is not None: fx["strength"] = R.number(f["strength"], p + ("strength",), 0, 1, "strength") or 1.0
        for k in ("at", "until"):
            if f.get(k) is not None: fx[k] = anchor_text(f[k]); fx["_" + k] = R.anchor(f[k], p + (k,), relative_ok=True)
        out.append(fx)
    return out


def _sfx_cue(R, raw, path, V, default_at=None, relative_ok=False):
    if isinstance(raw, str):
        toks = raw.split(); raw = {}
        if default_at is None:
            if len(toks) < 2: R.err(path, 'write a sound cue as "<anchor> <sound>", for example "S3:door knock".'); return None
            raw["at"] = toks.pop(0)
            if re.match(r"^\d+(\.\d+)?$", raw["at"]): raw["at"] = float(raw["at"])
        if not toks or len(toks) > 2: R.err(path, 'write a sound as "<sound>" or "<sound> <gain in dB>", for example "knock -3".'); return None
        raw["sound"] = toks[0]
        if len(toks) == 2:
            try: raw["gain"] = float(toks[1])
            except ValueError: R.err(path, 'the gain "%s" is not a number of dB.' % toks[1]); return None
    if not isinstance(raw, dict): R.err(path, 'write a sound cue as "S3:door knock" or {"at": "S3:door", "sound": "knock"}.'); return None
    R.keys(raw, path, ("at", "sound", "gain", "pan", "note"), ("sound",) if default_at is not None else ("at", "sound"))
    at = raw.get("at", default_at)
    a = R.anchor(at, path + ("at",) if "at" in raw else path, relative_ok=relative_ok) if at is not None else None
    name = R.one_of(raw.get("sound"), path, "sfx", V["sfx"], what="sound") if "sound" in raw else None
    gain = R.number(raw.get("gain", 0), path, -24, 12, "gain (dB)")
    pan = R.number(raw.get("pan", 0), path, -1, 1, "pan")
    if not (a and name): return None
    return {"at": anchor_text(at), "_anchor": a, "sound": name, "gain": float(gain or 0), "pan": float(pan or 0)}


# ============================================================ timelines
def timeline_id(sentences, duration):
    """Short fingerprint of a narration timeline. sentences.json, words.json and plan.json of one build carry the same one."""
    h = hashlib.sha1(json.dumps([[s["id"], s["text"], round(s["start"], 3), round(s["end"], 3)] for s in sentences] + [round(duration, 3)]).encode())
    return h.hexdigest()[:10]


def write_timeline(ep, sentence_times, word_times, folder, timing="real", source="", voice=None):
    """The ONE way sentences.json and words.json get written (the voice track calls this).
    sentence_times: [(start, end)] per narration sentence, seconds from the start of the clip.
    word_times:     [[(start, end), ...]] per sentence, one pair per word of studio.episode.split_words(sentence text).
    Returns (sentences_doc, words_doc). The clip length is the last word end + voice.tail, rounded up to a whole frame."""
    narr = ep["narration"]
    if len(sentence_times) != len(narr) or len(word_times) != len(narr): raise ValueError("need times for all %d sentences" % len(narr))
    sents, words, last = [], [], 0.0
    for s, (a, b), wt in zip(narr, sentence_times, word_times):
        if len(wt) != len(s["words"]): raise ValueError("%s has %d words (%s) but %d word times were given" % (s["id"], len(s["words"]), numbered(s["words"]), len(wt)))
        if not (last - 1e-6 <= a < b): raise ValueError("%s: start %.3f end %.3f do not follow the sentence before (ends %.3f)" % (s["id"], a, b, last))
        sents.append({"index": s["index"], "id": s["id"], "text": s["text"], "start": round(a, 3), "end": round(b, 3)})
        prev = a - 1e-6
        for n, (w, (w0, w1)) in enumerate(zip(s["words"], wt), 1):
            if not (prev <= w0 < w1 <= b + 1e-6): raise ValueError("%s word %d (%s): %.3f to %.3f is out of order or outside its sentence (%.3f to %.3f)" % (s["id"], n, w, w0, w1, a, b))
            words.append({"index": len(words), "sentence": s["index"], "sid": s["id"], "n": n, "word": w, "start": round(w0, 3), "end": round(w1, 3)})
            prev = w0
        last = b
    frames = int(math.ceil((last + ep["voice"]["tail"]) * FPS - 1e-9)); duration = frames / FPS
    head = {"version": SPEC_VERSION, "episode": ep["id"], "timeline_id": timeline_id(sents, duration), "timing": timing, "source": source,
            "fps": FPS, "frames": frames, "duration": round(duration, 6), "sample_rate": SAMPLE_RATE, "samples": frames * SAMPLES_PER_FRAME,
            "lead": ep["voice"]["lead"], "tail": ep["voice"]["tail"], "voice": voice or {k: ep["voice"][k] for k in ("engine", "voice", "speed")}}
    sd, wd = dict(head, sentences=sents), dict(head, words=words)
    os.makedirs(folder, exist_ok=True)
    for name, doc in (("sentences.json", sd), ("words.json", wd)):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f: json.dump(doc, f, indent=1, ensure_ascii=False)
    return sd, wd


def dry_timeline(ep, folder=None):
    """Estimated timing with no audio: about 178 words a minute at speed 1, words weighted by syllables. For storyboards only."""
    unit = 60.0 / 178 / 1.62                                      # seconds per weight unit (an average word weighs about 1.62)
    t, st, wt = ep["voice"]["lead"], [], []
    for s in ep["narration"]:
        sp = ep["voice"]["speed"] * s["speed"]; a = t; row = []
        for w in s["words"]:
            wgt = (syllables(w) + 0.55) * (0.5 if clean(w) in FUNC else 1.0); d = max(0.09, wgt * unit / sp)
            row.append((t, t + d)); t += d
            if re.search(r"[,;:—–]$", w): t += 0.12 / sp
        st.append((a, row[-1][1])); wt.append(row)
        gap = s["pause_after"] if s["pause_after"] is not None else ep["voice"]["gap"] if ep["voice"]["gap"] is not None else (0.32 if s["text"].rstrip('"”').endswith("?") else 0.27)
        t = row[-1][1] + gap
    return write_timeline(ep, st, wt, folder or os.path.join(build_dir(ep["id"]), "dry"), timing="estimate", source="dry_timeline")


def read_timeline(folder, ep=None):
    sd = json.load(open(os.path.join(folder, "sentences.json"), encoding="utf-8")); wd = json.load(open(os.path.join(folder, "words.json"), encoding="utf-8"))
    if sd.get("timeline_id") != wd.get("timeline_id"): raise ValueError("sentences.json and words.json in %s come from different voice runs (timeline_id differs)" % folder)
    if ep is not None:
        have = [(s["id"], s["text"]) for s in sd["sentences"]]; want = [(s["id"], s["text"]) for s in ep["narration"]]
        if have != want:
            k = next((i for i, (x, y) in enumerate(zip(have, want)) if x != y), min(len(have), len(want)))
            raise ValueError("the narration changed after the voice was made (first difference at sentence %d): run the voice step again" % (k + 1))
    return sd, wd


# ============================================================ plan = resolved episode + times
def plan(ep, sd, wd):
    """Put seconds and frame numbers on everything. Returns the plan (see STUDIO_SPEC.md section 5.9). Raises EpisodeError."""
    problems = []
    def add(level, where, msg):
        p = Problem(level, (), msg); p.where = where; problems.append(p)
    frames, duration = sd["frames"], sd["duration"]
    by = {(w["sentence"], w["n"]): w for w in wd["words"]}
    sent = {s["id"]: s for s in sd["sentences"]}

    def when(a, lead=0.0, start=0.0, end=None, prev=None):
        if a is None: return None
        if a["kind"] == "time": return a["t"]
        if a["kind"] == "rel": return (prev if prev is not None else start) + a["dt"]
        if a["kind"] == "edge": return start if a["edge"] == "start" else (duration if end is None else end)
        w = by[(a["sent"], a["n"])]
        return max(0.0, (w["end"] if a["edge"] == "end" else w["start"] - lead) + a["offset"])

    out = {k: ep[k] for k in ("version", "id", "title", "ai_tag", "series", "file", "cast")}
    out.update(timeline_id=sd["timeline_id"], timing=sd["timing"], fps=FPS, width=WIDTH, height=HEIGHT, frames=frames, duration=duration,
               voice=dict(ep["voice"], **{k: v for k, v in (sd.get("voice") or {}).items() if k in ("engine", "voice", "speed")}))
    out["narration"] = [dict({k: s[k] for k in ("index", "id", "text", "emphasis", "pause_after")}, start=sent[s["id"]]["start"], end=sent[s["id"]]["end"]) for s in ep["narration"]]

    # ---- shots
    starts, prev_t = [], None
    for s in ep["shots"]:
        t = 0.0 if s["index"] == 0 else when(s["_anchor"], lead=LIM["cut_lead_s"], prev=prev_t)
        f = min(frames, int(round(t * FPS)))
        if starts and f <= starts[-1]:
            add("error", "shot %d (at %s)" % (s["n"], s["at"]), "starts on frame %d, which is not after shot %d (frame %d). Move its anchor later." % (f, s["n"] - 1, starts[-1]))
            f = starts[-1] + 1
        starts.append(f); prev_t = f / FPS
    shots = []
    word_f = [int(w["start"] * FPS + 1e-6) for w in wd["words"]]
    for s, f0, f1 in zip(ep["shots"], starts, starts[1:] + [frames]):
        t0, t1 = f0 / FPS, f1 / FPS; where = "shot %d (at %s)" % (s["n"], s["at"]); d = t1 - t0
        if f1 <= f0: add("error", where, "starts after the end of the clip (%.2f s)." % duration)
        elif d < LIM["shot_min_s"] - 1e-6: add("error", where, "lasts %.2f s (%d frames). Nobody can read a shot shorter than %.1f s: merge it or move the next anchor." % (d, f1 - f0, LIM["shot_min_s"]))
        elif d > LIM["shot_max_s"] and s["n"] < len(ep["shots"]): add("warning", where, "lasts %.1f s. Shots are 1 to 3 seconds: cut to a new shot inside it." % d)
        elif d > LIM["shot_long_s"] and s["n"] < len(ep["shots"]): add("warning", where, "lasts %.1f s, a little long (1 to 3 seconds is the rule)." % d)
        sh = {k: copy.deepcopy(v) for k, v in s.items() if not k.startswith("_")}
        sh.update(start=round(t0, 4), end=round(t1, 4), f0=f0, f1=f1)
        if s["cam"]["frame"] == "insert" and f1 > f0:
            nwords = max([len(q["text"].split()) for q in s["props"]] or [0])
            if nwords > 2 and nwords > 4 * d: add("warning", where, "the prop shows %d words for %.1f s. Nobody reads faster than about 4 words a second: shorten the text or hold the shot longer." % (nwords, d))
        w0 = bisect.bisect_left(word_f, f0); w1 = bisect.bisect_left(word_f, f1); sh["words"] = [w0, w1]
        for c in sh["chars"]:
            acts = []
            for a in c["actions"]:
                ta = when(a["_anchor"], start=t0, end=t1, prev=t0) if a.get("_anchor") else t0
                acts.append({"do": a["do"], "t": round(min(max(ta, t0), t1), 4)})
            c["actions"] = acts
        for key in ("overlays", "fx"):
            for o in sh[key]:
                a = when(o.pop("_at", None), start=t0, end=t1, prev=t0); b = when(o.pop("_until", None), start=t0, end=t1, prev=t0)
                o["start"] = round(min(max(t0 if a is None else a, t0), t1), 4); o["end"] = round(min(max(t1 if b is None else b, o["start"]), t1), 4)
                o.pop("at", None); o.pop("until", None)
                if o["end"] - o["start"] < 0.2 and o["type"] not in ("flash",): add("warning", where, "the %s %s is on screen for under 0.2 s." % (o["type"], key[:-1] if key == "overlays" else "effect"))
        shots.append(sh)
    out["shots"] = shots

    # ---- captions: one word, or two when the first is a short joining word
    caps, W, k = [], wd["words"], 0
    emph = {(s["index"], n) for s in ep["narration"] for n in s["emphasis"]}
    while k < len(W):
        w = W[k]; group = [k]; key = (w["sentence"], w["n"]) in emph
        if k + 1 < len(W):
            nx = W[k + 1]
            if (nx["sentence"] == w["sentence"] and not key and (nx["sentence"], nx["n"]) not in emph and clean(w["word"]) in FUNC
                    and not re.search(r"[,.;:!?…—]$", w["word"]) and nx["start"] - w["end"] < 0.25
                    and len(caption_text(w["word"])) + 1 + len(caption_text(nx["word"])) <= 13):
                group.append(k + 1)
        caps.append({"text": " ".join(caption_text(W[i]["word"], key) for i in group), "words": group, "key": key, "sentence": w["sentence"],
                     "start": W[group[0]]["start"], "end": W[group[-1]]["end"], "f0": int(W[group[0]]["start"] * FPS + 1e-6)})
        k += len(group)
    for i, c in enumerate(caps):
        nxt = caps[i + 1]["f0"] if i + 1 < len(caps) else frames
        c["f1"] = max(c["f0"] + 1, min(nxt, int(math.ceil((c["end"] + 0.35) * FPS))))
        if c["f1"] <= c["f0"] or (i + 1 < len(caps) and nxt <= c["f0"]): add("error", "caption %d (%s)" % (i + 1, c["text"]), "shares a frame with the next caption: two words start within one frame in words.json.")
    out["captions"] = caps

    # ---- music
    mu = {k: ep["music"][k] for k in ("tempo", "key", "seed", "level")}
    secs = sorted(({"mood": s["mood"], "at": s["at"], "start": round(0.0 if (s["_anchor"].get("key") or (9,))[:2] == (0, 1) and not s["_anchor"].get("offset") else when(s["_anchor"]), 3)} for s in ep["music"]["sections"]), key=lambda x: x["start"])
    for a, b in zip(secs, secs[1:] + [None]): a["end"] = round(b["start"] if b else duration, 3)
    for a, b in zip(secs, secs[1:]):
        if b["start"] - a["start"] < 4.0: add("warning", "music.sections", 'the section "%s" lasts only %.1f s before "%s": too short to hear as a mood.' % (a["mood"], b["start"] - a["start"], b["mood"]))
    cues = [{"cue": c["cue"], "at": c["at"], "t": round(when(c["_anchor"]), 3), "auto": False} for c in ep["music"]["cues"]]
    S = sd["sentences"]
    if any(s["mood"] != "none" for s in secs):
        if not any(c["cue"] == "drop_out" for c in cues) and len(S) > 1: cues.append({"cue": "drop_out", "at": "%s:end" % S[-2]["id"], "t": round(S[-2]["end"], 3), "auto": True})
        if not any(c["cue"] == "end" for c in cues): cues.append({"cue": "end", "at": "%s:end+0.1" % S[-1]["id"], "t": round(min(duration - 0.5, S[-1]["end"] + 0.1), 3), "auto": True})
        if not any(c["cue"] == "lift" for c in cues): add("warning", "music.cues", 'no "lift" cue: the music will not lift at the turn of the story.')
    mu["sections"], mu["cues"] = secs, sorted(cues, key=lambda c: c["t"])
    out["music"] = mu

    # ---- sound effects
    sfx = []
    for c in ep["sfx"]:
        prev = starts[c["shot"]] / FPS if c.get("shot") is not None else None
        t = when(c["_anchor"], prev=prev) if not (c.get("shot") is not None and c["at"] == ep["shots"][c["shot"]]["at"]) else starts[c["shot"]] / FPS
        if t >= duration: add("error", "sfx cue %s at %s" % (c["sound"], c["at"]), "falls after the end of the clip."); continue
        sfx.append({"sound": c["sound"], "at": c["at"], "t": round(t, 3), "gain": c["gain"], "pan": c["pan"], "shot": c.get("shot")})
    out["sfx"] = sorted(sfx, key=lambda c: c["t"])

    # ---- the shape of the whole clip
    lens = sorted(s["end"] - s["start"] for s in shots)
    out["stats"] = {"words": len(W), "sentences": len(S), "shots": len(shots), "captions": len(caps), "shot_median_s": round(lens[len(lens) // 2], 2),
                    "shot_max_s": round(lens[-1], 2), "shot_min_s": round(lens[0], 2),
                    "words_per_minute": round(len(W) / max(1e-6, sum(s["end"] - s["start"] for s in S)) * 60)}
    mixf = {}
    for sh in shots: mixf[sh["cam"]["frame"]] = mixf.get(sh["cam"]["frame"], 0) + 1
    out["stats"]["framing"] = mixf
    if len(shots) >= 40:
        close = (mixf.get("ecu", 0) + mixf.get("cu", 0)) / len(shots); wide = mixf.get("wide", 0) / len(shots)
        if close < 0.30: add("warning", "the shots", "only %d%% are close-ups (ecu or cu). Faces carry the story: aim for 35%% or more." % round(close * 100))
        if wide > 0.15: add("warning", "the shots", "%d%% are wide shots. On a phone a wide shot is small people: keep them under 15%%." % round(wide * 100))
    if duration > LIM["clip_max_s"]: add("error", "the clip", "is %.1f s long. A Short may not pass 3 minutes: the limit here is %.0f s. Cut words." % (duration, LIM["clip_max_s"]))
    if any(p.level == "error" for p in problems): raise EpisodeError(problems, ep["id"])
    out["warnings"] = [str(p) for p in problems]
    return out


def make_plan(path, dry=False):
    """Load the episode, find (or estimate) its timeline, write plan.json. Returns (plan, path of plan.json)."""
    ep = load(path)
    folder = build_dir(ep["id"])
    if dry:
        folder = os.path.join(folder, "dry"); sd, wd = dry_timeline(ep, folder)
    else:
        if not os.path.exists(os.path.join(folder, "words.json")):
            raise EpisodeError([Problem("error", (), "there is no build/%s/words.json yet: run the voice step first, or use --dry for estimated timing." % ep["id"])], ep["id"])
        try: sd, wd = read_timeline(folder, ep)
        except ValueError as e: raise EpisodeError([Problem("error", (), str(e))], ep["id"])
    pl = plan(ep, sd, wd); pl["warnings"] = ep["warnings"] + pl["warnings"]
    out = os.path.join(folder, "plan.json")
    with open(out, "w", encoding="utf-8") as f: json.dump(pl, f, indent=1, ensure_ascii=False)
    return pl, out


def selfcheck():
    """The schema, vocab.json and the worked example must agree with each other."""
    bad = []
    schema = json.load(open(os.path.join(STUDIO, "episode.schema.json"), encoding="utf-8"))
    def walk(node, where):
        if isinstance(node, dict):
            if "x-vocab" in node:
                want = set(VOCAB[node["x-vocab"]]) | set(VOCAB.get(node.get("x-vocab-alias"), {}))
                if set(node.get("enum", [])) != want: bad.append("schema %s: enum differs from vocab.json '%s': %s" % (where, node["x-vocab"], sorted(set(node.get("enum", [])) ^ want)))
            for k, v in node.items(): walk(v, where + "/" + k)
        elif isinstance(node, list):
            for i, v in enumerate(node): walk(v, where + "/%d" % i)
    walk(schema, "")
    try:
        import jsonschema; jsonschema.Draft202012Validator.check_schema(schema)
    except ImportError: bad.append("the jsonschema package is not installed: the schema was not checked")
    except Exception as e: bad.append("episode.schema.json is not a valid schema: %s" % e)
    for k in OPEN_KINDS:
        for n in VOCAB[k]["core"]:
            if not ID_RE.match(n): bad.append("vocab.json %s: bad name %r" % (k, n))
    try:
        pl, out = make_plan(os.path.join(ROOT, "episodes", "_example.json"), dry=True)
        print("example: dry plan written to %s (%d shots, %.1f s)" % (os.path.relpath(out, ROOT), len(pl["shots"]), pl["duration"]))
    except EpisodeError as e: bad.append("episodes/_example.json does not load:\n" + str(e))
    for b in bad: print("PROBLEM", b)
    print("selfcheck: %s" % ("%d problem(s)" % len(bad) if bad else "schema, vocabulary and example agree"))
    return 1 if bad else 0


# ============================================================ command line
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    flags = [a for a in argv if a.startswith("--")]; args = [a for a in argv if not a.startswith("--")]
    cmd = args[0] if args else "help"
    try:
        if cmd == "vocab":
            v = vocabulary(args[1] if len(args) > 1 else None)
            def show(title, names): print("%-22s %s" % (title, "  ".join(sorted(names))))
            show("sets", v["set"]); show("props", v["prop"]); show("hair styles", v["hair"]); show("hair colours", VOCAB["hair_color"]); show("skin tones", VOCAB["skin"])
            show("accessories", v["accessory"]); show("costumes", v["costume"]); show("colours", VOCAB["palette"]); show("effects", v["effect"])
            show("framings", VOCAB["framing"]); show("camera moves", VOCAB["move"]); show("expressions", VOCAB["expr"]); show("face extras (+)", VOCAB["expr_mod"])
            show("poses", VOCAB["pose"]); show("actions", VOCAB["action"]); show("places", VOCAB["position"]); show("transitions", VOCAB["transition"])
            show("times of day", VOCAB["time"]); show("tints", VOCAB["tint"]); show("music moods", VOCAB["mood"]); show("music cues", VOCAB["cue"]); show("sounds", v["sfx"])
            extra = sorted("%s %s (%s)" % (k, n, f) for k in OPEN_KINDS for n, f in v["registered"][k].items() if n not in VOCAB[k]["core"])
            if extra: print("\nadded by packs and assets files:\n  " + "\n  ".join(extra))
            return 0
        if cmd in ("validate", "words", "plan") and len(args) == 2:
            if cmd == "plan":
                pl, out = make_plan(args[1], dry="--dry" in flags)
                for w in pl["warnings"]: print(w)
                st = pl["stats"]
                print("%s: %.1f s, %d frames, %d words at %d words a minute, %d shots (median %.1f s, longest %.1f s), %d captions, timing: %s" % (
                    os.path.relpath(out, ROOT), pl["duration"], pl["frames"], st["words"], st["words_per_minute"], st["shots"], st["shot_median_s"], st["shot_max_s"], st["captions"], pl["timing"]))
                return 0
            ep = load(args[1])
            if cmd == "words":
                for s in ep["narration"]: print("%-5s %s" % (s["id"], numbered(s["words"])))
                return 0
            for w in ep["warnings"]: print(w)
            print("OK  %s: %d sentences, %d words, %d characters, %d shots, %d sound cues, %d warnings" % (
                ep["file"], len(ep["narration"]), ep["word_count"], len(ep["cast"]), len(ep["shots"]), len(ep["sfx"]), len(ep["warnings"])))
            return 0
    except EpisodeError as e:
        name = e.name or (args[1] if len(args) > 1 else "")
        for p in e.problems: print("%s: %s" % (name, p))
        n = len([p for p in e.problems if p.level == "error"])
        print("%d error%s in %s. Nothing was built." % (n, "" if n == 1 else "s", name))
        return 1
    except OSError as e:
        print("cannot read %s: %s" % (args[1] if len(args) > 1 else "", e)); return 1
    if cmd == "selfcheck": return selfcheck()
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
