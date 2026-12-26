# -*- coding: utf-8 -*-
"""Rise of Eros: the game's own names (Chinese / English / Japanese) of every exported model, outfit colour and suit,
read from the game's text table, written to html/official_names.json for the gallery cards (make_gallery.py shows
them under the card key and searches them: "星海琉璃" finds g03_outfit1).

    python official_names.py                  # read the game's texts, write html/official_names.json
    python official_names.py --check          # also list the gallery cards that got no name

Where the names come from: LOCALIZATION_DATASET (msgpack) in
%USERPROFILE%\\AppData\\LocalLow\\Pinkcore\\Rise of Eros\\anvil\\LOCALIZATION_DATASET (the game downloads a new one with
every update; rows are [key, en, ?, zh, ?, ja]):
  CharacterName      character_<Fam>                  伊娜丝                     -> characters  a
  BattleSuitName     suit_<Fam>_<N>_name              墨染金香                   -> models      g03
                     suit_<Fam>_swim|halloween|xmas_1_name                      -> models      a_swimsuit01 ...
  BattleSuitOutfit   <Fam>_<N>_outfit<k>_name         星海琉璃                   -> outfits     g03_outfit1
  AccessorySet       AccessorySet_<Fam>_<set>         圣夜赠礼                   -> suits       a01_2026xmas (SUIT_SETS)
  AccessoryPreview   Accessory_<Fam>_liteswim_SwimBra_Name / _SwimUnderwear_Name  -> suits       a01_swim
Our suit ids are the bundle names (accessory_components_pc_<id>_suit_<suit>.ab), the game's set keys are other words
(marry = Ines_bride, newyear = Kart_CNY), so SUIT_SETS below pairs them by hand.  Two pairs went by the pieces, not the
words: j01 defeatgod = Lynn_dancer (both: headpiece, veil, choker, bra, nipple rings, arm sleeve, panties, leg band,
stocking) and m01 doctor = Amano_SchoolNurse (glasses, white shirt, stethoscope; the set's own contacts = the pink
heart eyes of m01:doctor, see the 11-28 notes).  The fm suits (common horns / cuffs / leg rings of the three demon /
maiden forms, every family) have no set name of their own: the card says 魔化部件.
"""
import argparse
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "html", "official_names.json")
PAGE = os.path.join(HERE, "html", "index.html")
DATASET = os.path.expandvars(r"%USERPROFILE%\AppData\LocalLow\Pinkcore\Rise of Eros\anvil\LOCALIZATION_DATASET")

# family letter -> (key in BattleSuitName / BattleSuitOutfit, key in CharacterName / AccessorySet / AccessoryPreview)
FAMILIES = {"a": ("Ines", "Ines"), "b": ("Kart", "Kart"), "c": ("Misa", "Misa"), "d": ("Erin", "Erin"),
            "e": ("Miri", "Miri"), "f": ("Rana", "Rana"), "g": ("Luf", "Luf"), "h": ("Fen", "Fen"),
            "i": ("Sera", "Sera"), "j": ("Lynn", "Lynn"), "k": ("Keleira", "Keleira"), "l": ("SFox", "SweetieFox"),
            "m": ("Amano", "Amano")}
SPECIAL = {"swim": "swimsuit", "halloween": "halloween", "xmas": "xmas"}   # suit_<Fam>_swim_1 -> <x>_swimsuit01

# suit card key -> AccessorySet_<value> (or (value, note) for a variant of the same set)
SUIT_SETS = {
    "a01_2026xmas": "Ines_26Xmas", "a01_2026xmas_open": ("Ines_26Xmas", "胸罩开"), "a01_marry": "Ines_bride",
    "a01_sleepwear": "Ines_sleepwear", "a01_teacher": "Ines_teacher",
    "b01_catwoman": "Kart_catwoman", "b01_jeans": "Kart_jeans", "b01_newyear": "Kart_CNY", "b01_police": "Kart_police",
    "b01_wulin": "Kart_Wulin",
    "c01_bohemia": "Misa_Boho", "c01_prisoner": "Misa_prisoner", "c01_student": "Misa_student",
    "d01_archer": "Erin_archer", "d01_sm": "Erin_SM", "d01_succubus": "Erin_succubus",
    "e01_latex": "Miri_LatexSuit", "e01_latex_v2": ("Miri_LatexSuit", "v2 黑色网格"), "e01_nurse": "Miri_nurse",
    "e01_sm": "Miri_SM",
    "f01_2024_xmas": "Rana_xmas", "f01_cow": "Rana_cow", "f01_maid": "Rana_maid", "f01_newyear": "Rana_lunar",
    "f01_oni": "Rana_Oni",
    "g01_2025_rabbitgirl": "Luf_rabbitgirl", "g01_bride": "Luf_bride", "g01_secretary": "Luf_secretary",
    "g01_sleepwear": "Luf_sleepwear", "g01_sweater": "Luf_sweater", "g01_yoga": "Luf_yoga",
    "h01_nurse": "Fen_nurse",
    "i01_sailor": "Sera_sailor",
    "j01_2025_newyear": "Lynn_CNY", "j01_coffeegirl": "Lynn_coffeegirl", "j01_defeatgod": "Lynn_dancer",
    "j01_idol": "Lynn_idol", "j01_prouniform": "Lynn_ProUniform", "j01_racequeen": "Lynn_racequeen",
    "j01_stewardess": "Lynn_stewardess",
    "k01_2025xmas": "Keleira_xmas", "k01_combat": "Keleira_combat", "k01_weddingdress": "Keleira_bride",
    "l01_visualkei": "SweetieFox_visualkei",
    "m01_doctor": "Amano_SchoolNurse", "m01_maid": "Amano_Maid", "m01_race": "Amano_Race",
}
SWIM_SUITS = {"swim", "swimsuit"}      # <id>_swim (l01: swimsuit) = the liteswim bra + bottom of that family


def load_tables():
    files = sorted(glob.glob(os.path.join(DATASET, "*")), key=os.path.getmtime)
    if not files:
        raise SystemExit("no LOCALIZATION_DATASET in %s (run the game once)" % DATASET)
    import msgpack
    with open(files[-1], "rb") as fh:
        data = msgpack.unpackb(fh.read(), raw=False, strict_map_key=False)
    tables = data[0] if isinstance(data, list) else data
    out = {}
    for name, rows in tables.items():
        if not isinstance(rows, list):
            continue
        table = {}
        for r in rows:
            if isinstance(r, list) and len(r) >= 4 and isinstance(r[0], str):
                text = lambda i: (r[i] if len(r) > i and isinstance(r[i], str) else "").strip()  # noqa: E731
                table[r[0].lower()] = {"zh": text(3), "en": text(1), "ja": text(5)}
        out[name] = table
    stamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(files[-1])))
    return out, "%s (%s)" % (os.path.basename(files[-1]), stamp)


def build(tables):
    names = {"characters": {}, "models": {}, "outfits": {}, "suits": {}}
    by_suit_key = {v[0].lower(): k for k, v in FAMILIES.items()}
    for letter, (_suit_key, char_key) in FAMILIES.items():
        row = tables.get("CharacterName", {}).get("character_%s" % char_key.lower())
        if row:
            names["characters"][letter] = row
    for key, row in tables.get("BattleSuitName", {}).items():
        m = re.match(r"suit_([a-z]+)_(?:(\d+)|([a-z]+)_(\d+))_name$", key)
        if not m or m.group(1) not in by_suit_key:
            continue
        letter = by_suit_key[m.group(1)]
        if m.group(2):
            names["models"]["%s%02d" % (letter, int(m.group(2)))] = row
        elif m.group(3) in SPECIAL:
            names["models"]["%s_%s%02d" % (letter, SPECIAL[m.group(3)], int(m.group(4)))] = row
    for key, row in tables.get("BattleSuitOutfit", {}).items():
        m = re.match(r"([a-z]+)_(\d+)_outfit(\d+)_name$", key)
        if m and m.group(1) in by_suit_key:
            names["outfits"]["%s%02d_outfit%s" % (by_suit_key[m.group(1)], int(m.group(2)), m.group(3))] = row
    sets = tables.get("AccessorySet", {})
    for card, value in SUIT_SETS.items():
        set_key, note = value if isinstance(value, tuple) else (value, "")
        row = sets.get("accessoryset_%s" % set_key.lower())
        if row:
            names["suits"][card] = dict(row, note=note)
    preview = tables.get("AccessoryPreview", {})
    for letter, (_suit_key, char_key) in FAMILIES.items():
        bra = preview.get("accessory_%s_liteswim_swimbra_name" % char_key.lower())
        bottom = preview.get("accessory_%s_liteswim_swimunderwear_name" % char_key.lower())
        if bra and bottom:
            row = {lang: " / ".join(x for x in (bra[lang], bottom[lang]) if x) for lang in ("zh", "en", "ja")}
            for suit in SWIM_SUITS:
                names["suits"]["%s01_%s" % (letter, suit)] = dict(row, note="泳装")
    return names


def page_cards():
    if not os.path.isfile(PAGE):
        return []
    with open(PAGE, encoding="utf-8") as fh:
        text = fh.read()
    return re.findall(r'data-kind="(\w+)">.*?<h3>([^<]+)</h3>', text, re.S)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="list the gallery cards that get no name")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    tables, source = load_tables()
    names = build(tables)
    data = {"_comment": "written by official_names.py from the game's LOCALIZATION_DATASET; read by make_gallery.py",
            "source": source}
    data.update({k: dict(sorted(v.items())) for k, v in names.items()})
    tmp = args.out + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    os.replace(tmp, args.out)
    print("names: %d characters, %d models, %d outfits, %d suits  <- %s"
          % tuple([len(names[k]) for k in ("characters", "models", "outfits", "suits")] + [source]))
    print("wrote %s" % args.out)
    if args.check:
        sys.path.insert(0, os.path.join(HERE, "html"))
        import make_gallery
        make_gallery.NAMES.clear()
        make_gallery.NAMES.update(data)
        missing = [(kind, key) for kind, key in page_cards() if not make_gallery.card_name(key, kind)[0]]
        print("gallery cards without a name: %d" % len(missing))
        for kind, key in missing:
            print("   %-6s %s" % (kind, key))


if __name__ == "__main__":
    main()
