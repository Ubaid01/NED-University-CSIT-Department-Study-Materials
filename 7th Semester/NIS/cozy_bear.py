"""
CozyBear Cipher

Flow:
  Plaintext
    -> Playfair            (disclosed technique, key withheld from Red Team)
    -> pad to multiple of 3 (X)
    -> Vigenere             (hidden)
    -> Technique 1: Nonlinear-ish Feedback Shift, chained, 3-letter blocks
    -> Ciphertext (letters)

All secrets below are placeholders -- change every KEY_* before submitting.
Words to encrypt must consist of A-Z only.
"""

import math

#
#   KEY_PLAYFAIR -- DISCLOSED to Red Team, alongside the fact that Playfair
#                   is the one named technique. This is the ONLY key handed
#                   over. Everything below stays hidden.
#   SECOND_KEY -- hidden
#   SECOND_KEY       -- hidden, drives Technique 1's a/b/c constants and seed
# ---------------------------------------------------------------------------

KEY_PLAYFAIR = "MONARCHY"   # <-- disclosed
SECOND_KEY = "WIZARDSPIDER"     # <-- hidden

# Playfair

def playfair_square(key):
    key = "".join(dict.fromkeys((key + "ABCDEFGHIKLMNOPQRSTUVWXYZ").upper().replace("J", "I")))
    return [key[i:i + 5] for i in range(0, 25, 5)]


def _pf_pos(square, ch):
    for r, row in enumerate(square):
        if ch in row:
            return r, row.index(ch)


def _pf_prepare(text):
    text = text.upper().replace("J", "I")
    out = []
    i = 0
    while i < len(text):
        a = text[i]
        b = text[i + 1] if i + 1 < len(text) else "X"
        if a == b:
            out.append(a + "X")
            i += 1
        else:
            out.append(a + b)
            i += 2
    if len(out[-1]) == 1:
        out[-1] += "X"
    return out


def playfair_encrypt(text, key=KEY_PLAYFAIR):
    sq = playfair_square(key)
    result = ""
    for a, b in _pf_prepare(text):
        ra, ca = _pf_pos(sq, a)
        rb, cb = _pf_pos(sq, b)
        if ra == rb:
            result += sq[ra][(ca + 1) % 5] + sq[rb][(cb + 1) % 5]
        elif ca == cb:
            result += sq[(ra + 1) % 5][ca] + sq[(rb + 1) % 5][cb]
        else:
            result += sq[ra][cb] + sq[rb][ca]
    return result


def playfair_decrypt(text, key=KEY_PLAYFAIR):
    text = text.upper().replace("J", "I")   # mirror encryption's I/J merge; tampered/garbage
    if len(text) % 2:                       # tampered input can end up odd-length after
        text += "X"                         # padding-strip; pad so digraph pairing still works
    sq = playfair_square(key)               # input can otherwise contain a 'J' the grid lacks
    result = ""
    for i in range(0, len(text), 2):
        a, b = text[i], text[i + 1]
        ra, ca = _pf_pos(sq, a)
        rb, cb = _pf_pos(sq, b)
        if ra == rb:
            result += sq[ra][(ca - 1) % 5] + sq[rb][(cb - 1) % 5]
        elif ca == cb:
            result += sq[(ra - 1) % 5][ca] + sq[(rb - 1) % 5][cb]
        else:
            result += sq[ra][cb] + sq[rb][ca]
    return result


# Vigenere
def vigenere(text, key, sign):
    return "".join(
        chr((ord(c) - 65 + sign * (ord(key[i % len(key)]) - 65)) % 26 + 65)
        for i, c in enumerate(text)
    )


# Technique 1 -- Nonlinear-ish Feedback Shift, chained (3-letter blocks)
T1_BLOCK = 3


def _t1_abc(keyword):
    vals = [ord(c) - 65 for c in keyword.upper()]
    s = sum(vals)
    a = (vals[0] + s) % 26 or 1
    b = (vals[-1] + 2 * s) % 26 or 1
    c = sum(v * (i + 1) for i, v in enumerate(vals)) % 26
    return a, b, c


def _t1_seed(keyword):
    return sum(ord(c) - 65 for c in keyword.upper()) % 26


def _t1_shift(a, b, c, x):
    return (a * x * x + b * x + c) % 26


def technique1_encrypt(text, keyword=SECOND_KEY):
    assert len(text) % T1_BLOCK == 0, "input must already be padded to a multiple of 3"
    a, b, c = _t1_abc(keyword)
    x = _t1_seed(keyword)
    out = []
    for i in range(0, len(text), T1_BLOCK):
        block = text[i:i + T1_BLOCK]
        shift = _t1_shift(a, b, c, x)
        out.append("".join(chr((ord(ch) - 65 + shift) % 26 + 65) for ch in block))
        x = sum(ord(ch) - 65 for ch in block) % 26   # next x from THIS block's original letters
    return "".join(out)


def technique1_decrypt(text, keyword=SECOND_KEY):
    a, b, c = _t1_abc(keyword)
    x = _t1_seed(keyword)
    out = []
    for i in range(0, len(text), T1_BLOCK):
        block = text[i:i + T1_BLOCK]
        shift = _t1_shift(a, b, c, x)
        orig = "".join(chr((ord(ch) - 65 - shift) % 26 + 65) for ch in block)
        out.append(orig)
        x = sum(ord(ch) - 65 for ch in orig) % 26
    return "".join(out)


# Full pipeline

def encrypt_word(word):
    s = playfair_encrypt(word, KEY_PLAYFAIR)
    s += "X" * (-len(s) % T1_BLOCK)   # pad ONCE, here, before any layer that must round-trip it
    s = vigenere(s, SECOND_KEY, +1)
    s = technique1_encrypt(s, SECOND_KEY)
    return s


def decrypt_word(ct):
    s = technique1_decrypt(ct, SECOND_KEY)
    s = vigenere(s, SECOND_KEY, -1)
    s = s.rstrip("X")                      # strip the padding right after undoing Vigenere,
    s = playfair_decrypt(s, KEY_PLAYFAIR)  # before Playfair decrypt ever sees it
    return s


if __name__ == "__main__":
    words = "HELLO SECURITY NETWORK COMPUTER CRYPTO FIREWALL PASSWORD DATABASE MALWARE ENCRYPT".split()
    for w in words:
        expected = playfair_decrypt(playfair_encrypt(w, KEY_PLAYFAIR), KEY_PLAYFAIR)  # Playfair's own true round-trip
        ct = encrypt_word(w)
        pt = decrypt_word(ct)
        status = "OK" if pt == expected else f"MISMATCH (got {pt}, expected {expected})"
        print(f"{w:10s} -> {ct:20s} -> {status}")



# """
# BlueShield Challenge Dataset Generator
# ---------------------------------------
# Edit WORDS below with your own 10 words, edit SEED to whatever you like,
# then run this file. It will:

#   1. Encrypt each word with blueshield_cipher.encrypt_word
#   2. Choose 3 of the 10 pairs to secretly corrupt
#   3. Apply a DIFFERENT kind of tamper to each of the 3, so the errors don't
#      share one detectable pattern (spotting one wrong pair shouldn't tell
#      Red Team how to spot the other two)
#   4. Print the PUBLIC table -- this goes to Red Team
#   5. Print the PRIVATE answer key -- keep this for yourselves only

# Words must be A-Z only, no spaces, no digits.
# """
# import random
# from blueshield_cipher import encrypt_word, decrypt_word

# # ---------------------------------------------------------------------------
# WORDS = ["HELLO", "SECURITY", "NETWORK", "COMPUTER", "CRYPTO",
#          "FIREWALL", "PASSWORD", "DATABASE", "MALWARE", "ENCRYPT"]
# assert len(WORDS) == 10, "need exactly 10 words"

# SEED = 42   # change this -- it decides which 3 pairs are wrong + how they're tampered
# # ---------------------------------------------------------------------------

# ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# def tamper_letter_substitute(ct, rng):
#     """Change a single letter to a different letter."""
#     letters = list(ct)
#     pos = rng.randrange(len(letters))
#     old = letters[pos]
#     letters[pos] = rng.choice([c for c in ALPHABET if c != old])
#     return "".join(letters)


# def tamper_adjacent_swap(ct, rng):
#     """Swap two adjacent letters."""
#     letters = list(ct)
#     pos = rng.randrange(len(letters) - 1)
#     letters[pos], letters[pos + 1] = letters[pos + 1], letters[pos]
#     if letters[pos] == letters[pos + 1]:            # swap had no effect -> shift by one and retry
#         pos = (pos + 1) % (len(letters) - 1)
#         letters[pos], letters[pos + 1] = letters[pos + 1], letters[pos]
#     return "".join(letters)


# def tamper_letter_shift(ct, rng):
#     """Shift one letter forward/back by 1-3 positions (mod 26)."""
#     letters = list(ct)
#     pos = rng.randrange(len(letters))
#     delta = rng.choice([-3, -2, -1, 1, 2, 3])
#     letters[pos] = chr((ord(letters[pos]) - 65 + delta) % 26 + 65)
#     return "".join(letters)


# TAMPERS = [tamper_letter_substitute, tamper_adjacent_swap, tamper_letter_shift]


# def build_dataset(words, seed):
#     rng = random.Random(seed)
#     rows = [[w, encrypt_word(w)] for w in words]

#     bad_idx = rng.sample(range(len(words)), 3)
#     tampers = TAMPERS[:]
#     rng.shuffle(tampers)

#     applied = {}
#     for idx, tamper_fn in zip(bad_idx, tampers):
#         w, ct = rows[idx]
#         for _ in range(20):                     # retry if tamper happens to still decrypt correctly
#             tampered = tamper_fn(ct, rng)
#             if decrypt_word(tampered) != w:
#                 break
#         else:
#             raise RuntimeError(f"could not produce a genuinely wrong pair for {w}")
#         rows[idx][1] = tampered
#         applied[idx] = tamper_fn.__name__

#     return rows, sorted(bad_idx), applied


# if __name__ == "__main__":
#     rows, bad_idx, applied = build_dataset(WORDS, SEED)

#     print("=" * 50)
#     print("PUBLIC CHALLENGE TABLE -- give this to Red Team")
#     print("=" * 50)
#     print(f"{'#':<3}{'Plaintext':<12}{'Ciphertext'}")
#     for i, (w, ct) in enumerate(rows, 1):
#         print(f"{i:<3}{w:<12}{ct}")

#     print()
#     print("=" * 50)
#     print("PRIVATE ANSWER KEY -- do NOT share with Red Team")
#     print("=" * 50)
#     print("Wrong pair numbers:", [i + 1 for i in bad_idx])
#     for idx in bad_idx:
#         print(f"  #{idx + 1} ({WORDS[idx]}): tampered via {applied[idx]}")
#     print("\nCorrect ciphertexts for the tampered pairs (for your own grading/reference):")
#     for idx in bad_idx:
#         print(f"  #{idx + 1} {WORDS[idx]:<12}{encrypt_word(WORDS[idx])}")
