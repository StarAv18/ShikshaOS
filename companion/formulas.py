"""Small, strict worked examples. Only numbers and known units enter arithmetic."""

import math
import re

EXAMPLES = (
    "4 - (-3)",
    "3x + 1, x = -2",
    "(-4)²",
    "vertex y = 2(x - 3)^2 + 5",
    "factor x^2 + 5x + 6",
    "speed 60 m in 5 s",
    "acceleration 14 m/s to 2 m/s in 3 s",
    "free fall 2 s g=10 m/s²",
    "range 10 m/s 45° g=10 m/s²",
    "pendulum 1 m g=9.8 m/s²",
)
HINDI_EXAMPLES = (
    "४ - (-३)",
    "३x + १, x = -२",
    "-४ का वर्ग",
    "शीर्ष y = २(x - ३)^2 + ५",
    "गुणनखंड x^2 + ५x + ६",
    "चाल ६० मीटर ५ सेकंड में",
    "त्वरण १४ m/s से २ m/s ३ सेकंड में",
    "मुक्त पतन २ सेकंड g=१० m/s²",
    "परास १० m/s ४५ डिग्री g=१० m/s²",
    "लोलक १ मीटर g=९.८ m/s²",
)
NUMBER = r"([0-9]{1,5}(?:\.[0-9]{1,3})?)"
INTEGER = r"(-?[0-9]{1,5})"
TERM = r"([+-][0-9]{1,5})"


def worked(q):
    if q in ("examples", "help", "उदाहरण", "मदद"):
        return "Try a pattern with your own numbers • अपने अंक डालें\n" + "\n".join(
            EXAMPLES
        )
    hindi = bool(re.search("[ऀ-ॿ]", q))
    q = (
        q.replace("²", "^2")
        .replace("मीटर", "m")
        .replace("सेकंड", "s")
        .replace("सेकण्ड", "s")
        .replace("डिग्री", "°")
    )
    q = q.translate(str.maketrans("०१२३४५६७८९", "0123456789"))

    def note(n, en, hi):
        return f"{hi if hindi and hi else en} · {'पाठ' if hindi else 'Field note'} {n:02d}."

    compact = q.replace(" ", "") if not re.search(r"[0-9] [0-9]", q) else ""
    m = re.fullmatch(INTEGER + r"-\(-([0-9]{1,5})\)", compact)
    if m:
        a, b = map(int, m.groups())
        return note(1, f"{a} − (−{b}) = {a} + {b} = {a + b}", "")
    m = re.fullmatch(INTEGER + "x" + TERM + ",x=" + INTEGER, compact)
    if m:
        a, b, x = map(int, m.groups())
        return note(2, f"{a} × ({x}) {b:+d} = {a * x} {b:+d} = {a * x + b}", "")
    m = re.fullmatch(r"\(" + INTEGER + r"\)\^2", compact) or re.fullmatch(
        INTEGER + r" (?:का वर्ग(?: क्या है)?|ka square)", q
    )
    if m:
        x = int(m[1])
        expr = f"({x}) × ({x}) = {x * x}"
        return note(3, expr, expr)
    m = re.fullmatch(
        r"(?:vertex|शीर्ष)y=" + INTEGER + r"\(x" + TERM + r"\)\^2" + TERM, compact
    )
    if m:
        a, b, c = map(int, m.groups())
        if a == 0:
            return note(
                4,
                "A constant has no unique vertex",
                "स्थिर फलन का एक अद्वितीय शीर्ष नहीं है",
            )
        vertex = f"x {b:+d} = 0 → ({-b}, {c})"
        return note(
            4,
            vertex + (" minimum" if a > 0 else " maximum"),
            vertex + (" न्यूनतम" if a > 0 else " अधिकतम"),
        )
    m = re.fullmatch(r"(?:factor|गुणनखंड)x\^2" + TERM + "x" + TERM, compact)
    if m:
        b, c = map(int, m.groups())
        d = b * b - 4 * c
        if d < 0 or math.isqrt(d) ** 2 != d:
            return note(
                5,
                f"Discriminant {d}. No integer linear factors",
                f"विविक्तकर {d} है। पूर्णांक रैखिक गुणनखंड नहीं हैं",
            )
        u = (b + math.isqrt(d)) // 2
        v = b - u
        expr = f"({u}) + ({v}) = {b}, ({u}) × ({v}) = {c} → (x{u:+d})(x{v:+d})"
        return note(5, expr, expr)
    m = re.fullmatch(
        r"(?:चाल |गति |chaal )" + NUMBER + r" m (?:में |in )?" + NUMBER + r" s(?: में)?", q
    )
    if m:
        d, t = map(float, m.groups())
        if t == 0:
            return note(6, "Time must be positive", "समय शून्य से अधिक होना चाहिए")
        expr = f"{m[1]} ÷ {m[2]} ≈ {d / t:.6g} m/s"
        return note(6, "Average speed = " + expr, "औसत चाल = " + expr)
    speed = r"(-?[0-9]{1,5}(?:\.[0-9]{1,3})?) m/s"
    m = re.fullmatch(
        r"(?:acceleration|त्वरण) "
        + speed
        + r" (?:to|से) "
        + speed
        + r" (?:in )?"
        + NUMBER
        + r" s(?: में)?",
        q,
    )
    if m:
        u, v, t = map(float, m.groups())
        if t == 0:
            return note(7, "Time must be positive", "समय शून्य से अधिक होना चाहिए")
        expr = f"({m[2]} − ({m[1]})) ÷ {m[3]} ≈ {(v - u) / t:.6g} m/s²"
        return note(7, "Average acceleration = " + expr, "औसत त्वरण = " + expr)
    gravity = r" g ?= ?" + NUMBER + r" m/s\^2"
    for n, pattern in (
        (8, r"(?:free fall|मुक्त पतन) " + NUMBER + " s"),
        (9, r"(?:range|परास) " + NUMBER + " m/s " + NUMBER + " ?°"),
        (10, r"(?:pendulum|लोलक) " + NUMBER + " m"),
    ):
        m = re.fullmatch(pattern + gravity, q)
        if not m:
            continue
        x, g = float(m[1]), float(m.groups()[-1])
        if not g or (n == 10 and not x):
            return note(
                n,
                "Gravity and pendulum length must be positive",
                "गुरुत्वीय त्वरण और लोलक की लंबाई धनात्मक होने चाहिए",
            )
        if n == 8:
            expr = f"gt²/2 = {m[2]} × {m[1]}² / 2 ≈ {g * x * x / 2:.6g} m"
            return note(
                n, "From rest, no drag. " + expr, "विराम से, बिना वायु प्रतिरोध। " + expr
            )
        if n == 9:
            a = float(m[2])
            if a > 90:
                return note(n, "Use 0° to 90°", "0° से 90° के बीच चुनें")
            distance = 0 if a == 90 else x * x * math.sin(math.radians(2 * a)) / g
            expr = f"v² sin(2θ)/g = {m[1]}² sin(2 × {m[2]}°)/{m[3]} ≈ {distance:.6g} m"
            return note(
                n,
                "Level landing, no drag. " + expr,
                "समान ऊँचाई, बिना वायु प्रतिरोध। " + expr,
            )
        expr = f"2π√(L/g) = 2π√({m[1]}/{m[2]}) ≈ {2 * math.pi * math.sqrt(x / g):.6g} s"
        return note(n, "Small swings. " + expr, "छोटे दोलन। " + expr)
    return None
