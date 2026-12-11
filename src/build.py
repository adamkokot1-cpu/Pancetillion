import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import LEVELS_RAW, PLAYERS_RAW, VICTORS, HALLOWEEN, HARDEST, COUNTRIES

def strip_tag(n):
    return re.sub(r"^\[[^\]]*\]\s*", "", n).strip()

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)

# ---------- levels ----------
levels = {}
for line in LEVELS_RAW.strip().splitlines():
    name, cat, pub, ver, cre, comp, diff, upll, tags = line.split("|")
    levels[name] = dict(name=name, cat=cat, pub=pub, ver=strip_tag(ver), creators=[c.strip() for c in cre.split(",")],
                        comp=int(comp), diff=diff, upll=int(upll), tags=[int(t) for t in tags.split(",") if t])
assert len(levels) == 113, len(levels)

players = {}
for line in PLAYERS_RAW.strip().splitlines():
    rank, name, cc = line.split("|")
    players[strip_tag(name).lower()] = dict(name=name, rank=int(rank), cc=cc)

def prank(n):
    return players.get(strip_tag(n).lower(), {}).get("rank", 95)

LEVEL_ALIASES = {
    "BLT Sandwitch Finale": ["BLT Sandwich Finale", "BLT"],
    "Abbysal Anarchy": ["Abyssal Anarchy"],
    "Penceta Space 2": ["Panceta Space 2"],
    "Baconscapes 2 Infinity X": ["Baconscapes 2", "Baconscapes 2 Infinity"],
    "Gluttony 2 Infinity": ["Gluttony 2"],
    "MONTAGEM BACON II": ["Montagem Bacon 2"],
    "PLACE MONTAGEM BACON": ["Place Montagem"],
    "Silent pancetastep 2": ["Silent Panceta Step 2"],
    "Silent Pancetastep": ["Silent Panceta Step"],
    "Pancetas Happy Day": ["Panceta Happy Day", "Pancetas Happy Days"],
    "PancetasRatio": ["Pancetas Ratio", "Panceta Ratio"],
    "Panceta Lofi Tunes": ["Panceta Lo-fi Tunes"],
    "Panceta Lofi Tunes 2": ["Panceta Lo-fi Tunes 2"],
    "POTAL PANCETA": ["Portal Panceta"],
    "Wendy's baconator": ["Baconator", "Wendys"],
    "taylor swift demon": ["Taylor Swift"],
    "bart Panceta 67": ["Bart Panceta"],
    "Overplaced": ["Over placed"],
}
PLAYER_ALIASES = {
    "ace.3": ["ace"], "1xnpr0bab1y": ["1xnprobably", "probably"], "davidthegoat": ["David the goat", "David"],
    "playboicarti": ["Playboi Carti", "Carti"], "viclegoat": ["vic", "vicle"], "purplemodder": ["purple"],
    "elicopter26": ["elicopter", "helicopter26"], "s0datung": ["sodatung", "soda"], "caggybearbear": ["caggy"],
    "pancetaxd": ["panceta xd"], "Batman": ["luv batman"], "Aaronninowow": ["Aaron"], "chipychips": ["chipy chips", "chipy"],
    "sué": ["sue"], "River": ["river"],
}

def level_entry(n):
    return dict(n=n, a=LEVEL_ALIASES.get(n, []))

def player_entry(n):
    base = strip_tag(n)
    al = [base] if base != n else []
    al += PLAYER_ALIASES.get(base, [])
    return dict(n=n, a=al)

def level_fame(n):
    L = levels[n]
    f = 0.5 * (1 - (L["upll"] - 1) / 112) + 0.5 * min(1, L["comp"] / 20)
    if L["upll"] <= 3 or n in HARDEST[:3]:
        f += 0.25
    return f

def player_fame(n, verifier=None):
    f = 1 - (prank(n) - 1) / 92
    if verifier and strip_tag(n).lower() == strip_tag(verifier).lower():
        f += 0.35
    return f

def tiers_for(items, fame):
    """items: list of entries, fame: list of floats. Returns entries with tier + points."""
    order = sorted(range(len(items)), key=lambda i: (-fame[i], items[i]["n"].lower()))
    n = len(order)
    out = [None] * n
    # najbardziej niszowa = panceta
    pan = order[-1]
    rest = order[:-1]
    m = len(rest)
    small = {1: ["raw"], 2: ["raw", "cooked"], 3: ["raw", "medium", "burnt"], 4: ["raw", "medium", "cooked", "burnt"]}
    if m in small:
        tl = small[m]
    else:
        tl = []
        for k in range(m):
            q = (k + 0.5) / m
            tl.append("raw" if q < 0.28 else "medium" if q < 0.52 else "cooked" if q < 0.8 else "burnt")
    cooked_idx = [k for k, t in enumerate(tl) if t == "cooked"]
    for k, i in enumerate(rest):
        t = tl[k]
        if t == "raw": p = 10
        elif t == "medium": p = 30
        elif t == "burnt": p = 85
        else:
            j = cooked_idx.index(k)
            p = 50 if len(cooked_idx) == 1 else int(round((50 + 15 * j / (len(cooked_idx) - 1)) / 5) * 5)
        out[i] = dict(items[i], t=t, p=p)
    out[pan] = dict(items[pan], t="panceta", p=100)
    # kolejność: od najbardziej znanej
    return [out[i] for i in order]

questions = []

def add(qid, kind, text, hint, entries, fame):
    questions.append(dict(id=qid, kind=kind, q=text, h=hint, ans=tiers_for(entries, fame)))

# --- victors ---
def canon(n):
    p = players.get(strip_tag(n).lower())
    return p["name"] if p else n

for lvl, vs in VICTORS.items():
    vs = list(dict.fromkeys(canon(v) for v in vs))
    L = levels[lvl]
    ents = [player_entry(v) for v in vs]
    fame = [player_fame(v, L["ver"]) for v in vs]
    add("v-" + norm(lvl), "victor", f"Name a player who beat {lvl}",
        f"{len(vs)} victors on PLL+ (incl. the verifier)", ents, fame)

def lv_q(qid, text, hint, names):
    names = list(dict.fromkeys(names))
    add(qid, "level", text, hint, [level_entry(n) for n in names], [level_fame(n) for n in names])

def tagged(tid):
    return [n for n, L in levels.items() if tid in L["tags"]]

lv_q("memory", "Name a memory level", "Memory levels on the PLL", tagged(6) + ["Gluttony", "Ideation Panceta", "Abbysal Anarchy"])
lv_q("upll", "Name a UPLL level", "Levels in the UPLL only category", [n for n, L in levels.items() if L["cat"] == "upll"])
lv_q("top10", "Name a top 10 PLL level", "Hardest levels category (#1–#10)", HARDEST)
lv_q("wave", "Name a level tagged Wave", "Gamemode tags on PLL+", tagged(20))
lv_q("ship", "Name a level tagged Ship", "Gamemode tags on PLL+", tagged(17))
lv_q("long", "Name a level tagged Long", "Format tags on PLL+", tagged(27))
lv_q("halloween", "Name a level from the PLL Halloween Gauntlet", "Halloween 2026 gauntlet", HALLOWEEN)
lv_q("extended", "Name a level from the Extended list", "Positions #76–#89", [n for n, L in levels.items() if L["cat"] == "extended"])
lv_q("ver-swi", "Name a level verified by swi", "Verifier: swi", [n for n, L in levels.items() if L["ver"].lower() == "swi"])
lv_q("ver-vic", "Name a level verified by viclegoat", "Verifier: [LARP] viclegoat", [n for n, L in levels.items() if L["ver"].lower() == "viclegoat"])
lv_q("ver-zim", "Name a level verified by zim", "Verifier: [FRED] zim", [n for n, L in levels.items() if L["ver"].lower() == "zim"])
lv_q("cre-purple", "Name a level made by purplemodder", "purplemodder among the creators", [n for n, L in levels.items() if any(strip_tag(c).lower() == "purplemodder" for c in L["creators"])])
lv_q("cre-gdarisu", "Name a level made by gdarisu", "gdarisu among the creators", [n for n, L in levels.items() if any(c.lower() == "gdarisu" for c in L["creators"])])
lv_q("extreme", "Name an extreme demon on the PLL", "GD difficulty: Extreme Demon", [n for n, L in levels.items() if L["diff"] == "extreme-demon"])

def pl_q(qid, text, hint, names):
    add(qid, "player", text, hint, [player_entry(n) for n in names], [player_fame(n) for n in names])

pl_q("polish", "Name a Polish player on the PLL", "PL flag in the PLL+ player ranking", [p["name"] for p in players.values() if p["cc"] == "PL"])
pl_q("top15", "Name a top 15 player in the PLL ranking", "PLL+ player ranking", [p["name"] for p in sorted(players.values(), key=lambda p: p["rank"]) if p["rank"] <= 15])

# ---------- extra questions ----------
TAGQ = [(2,"Chokepoints","style"),(5,"Timings","style"),(7,"Learny","style"),(16,"Cube","gamemode"),(14,"Fast-paced","style"),
        (15,"Slow-paced","style"),(8,"High CPS","style"),(11,"Duals","style"),(3,"Nerve Control","style"),(4,"Flow","style"),
        (13,"Gimmicky","style"),(21,"Robot","gamemode")]
for tid, tname, tcat in TAGQ:
    lv_q("tag-" + norm(tname), f"Name a level tagged {tname}", f"{tcat.capitalize()} tags on PLL+", tagged(tid))

lv_q("high", "Name a level from the High range", "Positions #11–#20", [n for n, L in levels.items() if L["cat"] == "high"])
lv_q("mid", "Name a level from the Mid range", "Positions #21–#40", [n for n, L in levels.items() if L["cat"] == "mid"])
for diff, label in [("insane-demon","an insane demon"),("hard-demon","a hard demon"),("medium-demon","a medium demon"),("easy-demon","an easy demon")]:
    lv_q("diff-" + diff, f"Name {label} on the PLL", f"GD difficulty: {diff.replace('-', ' ').title()}", [n for n, L in levels.items() if L["diff"] == diff])
lv_q("nondemon", "Name a non-demon level on the PLL", "GD difficulty below Easy Demon", [n for n, L in levels.items() if "demon" not in L["diff"]])

def made_by(who):
    who = who.lower()
    return [n for n, L in levels.items() if any(strip_tag(c).lower() == who for c in L["creators"])]
lv_q("cre-swi", "Name a level made by swi", "swi among the creators", made_by("swi"))
lv_q("cre-zim", "Name a level made by zim", "zim among the creators", made_by("zim"))
lv_q("cre-elicopter", "Name a level made by elicopter26", "elicopter26 among the creators", made_by("elicopter26") + made_by("elicopter"))
lv_q("cre-chebugd", "Name a level made by chebugd", "chebugd among the creators", made_by("chebugd"))
lv_q("cre-1xn", "Name a level made by 1xnpr0bab1y", "1xnpr0bab1y among the creators", made_by("1xnpr0bab1y"))
lv_q("cre-vic", "Name a level made by viclegoat", "viclegoat among the creators", made_by("viclegoat"))
lv_q("ver-nabamoy", "Name a level verified by nabamoy", "Verifier: [LARP] nabamoy", [n for n, L in levels.items() if L["ver"].lower() == "nabamoy"])
lv_q("ver-david", "Name a level verified by DavidTheGoat", "Verifier: davidthegoat", [n for n, L in levels.items() if L["ver"].lower() == "davidthegoat"])
lv_q("only-ver", "Name a level only its verifier has beaten", "Exactly 1 completion on PLL+", [n for n, L in levels.items() if L["comp"] == 1])
lv_q("bacon-name", "Name a level with “bacon” in its name", "Any level on PLL+", [n for n in levels if "bacon" in n.lower()])

# Ruchy z historii PLL+ (pojedyncza zmiana pozycji samego levelu, era pll; bez przepchnięć przez inne levele
# i bez poprawek tuż po dodaniu). Sprawdzone 10.12.2026.
RAISED5 = ["Bacon Wave", "Rainbow Panceta", "Defeated Panceta", "Panceta Fun Wave", "bacon like panceta", "panceta madness"]      # 14→9 i 19→12, 46→41, 56→47, 52→45 i 89→80
LOWERED5 = ["Pancetavernus", "bart Panceta 67", "COOKED BACON", "Baconian Cipher", "Panceta Fun Wave", "MACETA"]  # 21→28, 12→19, 7→12, 12→17, 78→89
lv_q("raised5", "Name a level that was raised by at least 5 spots", "In one moderator move on PLL+ (pushes by other levels don't count)", RAISED5)
lv_q("lowered5", "Name a level that was lowered by at least 5 spots", "In one moderator move on PLL+ (pushes by other levels don't count)", LOWERED5)

pl_q("spain", "Name a Spanish player on the PLL", "ES flag in the PLL+ player ranking", [p["name"] for p in players.values() if p["cc"] == "ES"])
pl_q("larp", "Name a [LARP] member on the PLL", "Clan tag [LARP] in the player ranking", [p["name"] for p in players.values() if p["name"].startswith("[LARP]")])
pl_q("fred", "Name a [FRED] member on the PLL", "Clan tag [FRED] in the player ranking", [p["name"] for p in players.values() if p["name"].startswith("[FRED]")])
pl_q("rank16", "Name a player ranked #16–#30 on the PLL", "PLL+ player ranking", [p["name"] for p in sorted(players.values(), key=lambda p: p["rank"]) if 16 <= p["rank"] <= 30])

# ---------- dodane 11.12.2026 ----------
for tid, tname, tcat in [(26,"Short","format"),(12,"Visibility","style"),(1,"Overall","style"),(25,"Mini Wave","gamemode"),(31,"Solo","format")]:
    lv_q("tag-" + norm(tname), f"Name a level tagged {tname}", f"{tcat.capitalize()} tags on PLL+", tagged(tid))

def verified_by(who):
    return [n for n, L in levels.items() if L["ver"].lower() == who.lower()]
lv_q("ver-elicopter", "Name a level verified by elicopter26", "Verifier: [LARP] elicopter26", verified_by("elicopter26"))
lv_q("ver-gdarisu", "Name a level verified by gdarisu", "Verifier: gdarisu", verified_by("gdarisu"))
lv_q("ver-purple", "Name a level verified by purplemodder", "Verifier: [LARP] purplemodder", verified_by("purplemodder"))
lv_q("cre-s0datung", "Name a level made by s0datung", "s0datung among the creators", made_by("s0datung"))
lv_q("collab", "Name a level made by more than one creator", "2+ creators listed on PLL+", [n for n, L in levels.items() if len(L["creators"]) > 1])
lv_q("victors20", "Name a level with at least 20 victors", "Completions on PLL+", [n for n, L in levels.items() if L["comp"] >= 20])
lv_q("unbeaten", "Name a level nobody has beaten on PLL+", "0 completions recorded", [n for n, L in levels.items() if L["comp"] == 0])
lv_q("number-name", "Name a level with a number in its name", "Digits or Roman numerals count", [n for n in levels if re.search(r"\d", n) or re.search(r"\bII\b", n)])
lv_q("caps-name", "Name a level whose name is in ALL CAPS", "Exactly as written on PLL+", [n for n in levels if re.search(r"[A-Z]", n) and n == n.upper() and len(n) >= 3])
lv_q("panceta-name", "Name a level with “Panceta” in its name", "Any level on PLL+", [n for n in levels if "panceta" in n.lower()])

for cc_, cname in [("IT", "an Italian"), ("DE", "a German"), ("NL", "a Dutch"), ("GB", "a British")]:
    pl_q("cc-" + cc_.lower(), f"Name {cname} player on the PLL", f"{cc_} flag in the PLL+ player ranking", [p["name"] for p in players.values() if p["cc"] == cc_])
pl_q("rank31", "Name a player ranked #31–#50 on the PLL", "PLL+ player ranking", [p["name"] for p in sorted(players.values(), key=lambda p: p["rank"]) if 31 <= p["rank"] <= 50])
vers = list(dict.fromkeys(canon(L["ver"]) for L in levels.values()))
pl_q("verifiers", "Name a player who verified a level on the PLL", "Verifiers of current PLL+ levels", vers)

# countries
from collections import Counter
cc = Counter(p["cc"] for p in players.values() if p["cc"])
best_rank = {}
for p in players.values():
    if p["cc"]: best_rank[p["cc"]] = min(best_rank.get(p["cc"], 999), p["rank"])
ents = [dict(n=COUNTRIES[c][0], a=COUNTRIES[c][1] + [c]) for c in cc]
fame = [cc[c] / 9 + (1 - best_rank[c] / 93) * 0.6 for c in cc]
add("country", "player", "Name a country with a player on the PLL", "Flags in the PLL+ player ranking", ents, fame)

# wszystkie znane nazwy (do odrzucania "prawdziwych, ale złych" odpowiedzi)
known = [level_entry(n) for n in levels] + [player_entry(p["name"]) for p in players.values()]
for extra in ["greatcha00s", "avrzinho", "ramblexz", "batmanpanceta", "zStucc", "tung", "elicopter", "Pan_Quesito"]:
    known.append(dict(n=extra, a=[]))

out = dict(questions=questions, known=known)
json.dump(out, open(os.path.join(HERE, "questions.json"), "w"), ensure_ascii=False)

for q in questions[-25:]:
    print(f"\n[{q['id']}] {q['q']}  ({len(q['ans'])})")
    for t in ["raw", "medium", "cooked", "burnt", "panceta"]:
        xs = [f"{a['n']}({a['p']})" for a in q["ans"] if a["t"] == t]
        print(f"   {t:8}: {', '.join(xs)}")
print("\nquestions:", len(questions), " victor:", sum(q['kind']=='victor' for q in questions))
