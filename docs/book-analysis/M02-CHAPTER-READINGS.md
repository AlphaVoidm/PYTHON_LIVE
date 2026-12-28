# Module 02 Deep Chapter-Text Readings (Verified Excerpts)

**Date:** 2026-12-27 (Round 36)
**Method:** Actual PDF body-text extraction via `pypdf` and first-hand reading before updating `02-1-numbers-and-operators.mdx`.

## 1. `B3` (*Effective Python*, 2nd ed.) — Item 69 (PDF pp. 342–344)
- **Default precision:** `Decimal` provides **28 decimal places** by default, higher if configured.
- **Exact construction contrast:** `Decimal('1.45')` gives `1.45`; `Decimal(1.45)` gives `1.4499999999999999555910790149937383830547332763671875`.
- **Rounding control:** `cost.quantize(Decimal('0.01'), rounding=ROUND_UP)` prevents tiny billing amounts like `0.004166...` from rounding down to `0.00`.

## 2. `B4` (*Python Cookbook*, 3rd ed., 2013) — Ch. 3.1–3.2 (PDF pp. 101–104)
- **Negative `ndigits`:** `round(1627731, -1)` → `1627730`, `-2` → `1627700`, `-3` → `1628000`.
- **Format vs round:** Never use `round()` just to "fix" float accuracy; use formatting (`format(x, '0.2f')` / f-strings) for display.
- **Temporary precision:** `with localcontext() as ctx: ctx.prec = 50`.
- **Domain rule:** Science/engineering/graphics favor native `float` (speed, ~17 digits exceeds most physical measurements); finance/exact base-10 favors `Decimal`.

## 3. `B6` (*Learning Scientific Programming*, 2nd ed., 2020) — Ch. 2.2 (PDF pp. 25–27)
- **Right-associativity of `**`:** `2**2**3` is `2**(2**3) == 256`, **not** `(2**2)**3 == 64`.
- **Numbers as objects:** Complex numbers have `.real`/`.imag`; ints have `.bit_length()`.
- **Polymorphism of `abs()`:** `abs(-5.2) == 5.2`, `abs(3 + 4j) == 5.0` (modulus).
- **Tolerance check:** `math.isclose(a, b)` for floating-point comparison.
