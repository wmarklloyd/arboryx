import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'fonts/ttf/JasperaMono-Regular.ttf'); B = os.path.join(ROOT, 'fonts/ttf/JasperaMono-Bold.ttf')
L = ImageFont.Layout.RAQM
W, H = 1900, 2480
im = Image.new('RGB', (W, H), (250, 247, 240)); d = ImageDraw.Draw(im)
ink = (26, 24, 22); mute = (128, 116, 104); acc = (150, 60, 40)
d.text((70, 50), 'Jaspera Mono', font=ImageFont.truetype(B, 110, layout_engine=L), fill=ink)
d.text((76, 182), '1.0 — 1,339 glyphs · Latin, Greek, IPA, mathematics, box drawing · Regular & Bold',
       font=ImageFont.truetype(R, 27, layout_engine=L), fill=mute)
y = 250
def section(title):
    global y
    y += 26
    d.text((70, y), title, font=ImageFont.truetype(B, 30, layout_engine=L), fill=acc)
    y += 50
def lines(rows, size=30, font=R, step=1.42, feat=None):
    global y
    F = ImageFont.truetype(font, size, layout_engine=L)
    for r in rows:
        d.text((70, y), r, font=F, fill=ink, features=feat)
        y += int(size * step)
section('Languages')
lines(['Français : Où est la fenêtre ? Ça dépend — c’est l’hôtel « Âme ».',
       'Deutsch: Größe, Übermaß, Straße, GROẞE.    Polski: Zażółć gęślą jaźń.',
       'Čeština: Příliš žluťoučký kůň úpěl ďábelské ódy.   Română: Știință și țară.',
       'Tiếng Việt: Người ấy ở đâu? Những điều tốt đẹp nhất.',
       'Türkçe: Pijamalı hasta yağız şoföre çabucak güvendi.   Íslenska: Þórður, Ægir, ðá.',
       'Latviešu: ģērbšanās, ķēniņš, ļoti.   Lietuvių: ąžuolas, ūkis, įėjimas.',
       'IAST: saṃskṛtam, ṛṣi, jñāna, Kṛṣṇa, ātman, Śiva, ḍamaru.   Pīnyīn: nǚ, lǜ, xiǎo.',
       'Ελληνικά: Η γρήγορη καφέ αλεπού πηδάει πάνω από τον τεμπέλη σκύλο.'])
section('Phonetics (IPA)')
lines(['/ðə ˈkwɪk ˈbɹaʊn ˈfɒks/   [ˈθɪŋkɪŋ]   [ʃ ʒ ŋ ɾ ʔ ɑː ɛ ɔ ə ɐ ʌ ɪ ʊ ɸ β ɣ χ]',
       'Combining marks compose on any base: n̥ d̪ t̰ q̃ ẍ ŋ́ s̱ — and stack: ȫ ṓ ǚ ậ'])
section('Mathematics')
lines(['∀ε > 0 ∃δ > 0 : |x − a| < δ ⇒ |f(x) − L| < ε',
       '∫₀^∞ e⁻ˣ² dx = √π ⁄ 2      ∑ᵢ₌₁ⁿ i = n(n + 1)/2      ∏ₖ (1 − pₖ⁻ˢ)⁻¹ = ζ(s)',
       'x ∈ ℝ ∖ ℚ,  A ⊆ B ∪ C,  ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ ⊂ ℂ,  ∅ ∉ ∅',
       '∇·E = ρ/ε₀    ∂ψ/∂t = −(i/ℏ)Ĥψ    ⟨ψ|φ⟩ ≤ ‖ψ‖·‖φ‖    ⌊x⌋ ≤ x ≤ ⌈x⌉',
       '¬(p ∧ q) ≡ ¬p ∨ ¬q      Γ ⊢ φ ⇔ Γ ⊨ φ      f : A → B,  x ↦ x²',
       'α β γ δ ε ζ η θ ϑ ι κ λ μ ν ξ π ϖ ρ ϱ σ ς τ υ φ ϕ χ ψ ω   Γ Δ Θ Λ Ξ Π Σ Φ Ψ Ω',
       '± ∓ × ÷ ≈ ≅ ≃ ≠ ≡ ≤ ≥ ≪ ≫ ∝ ∞ ∂ ∇ ∮ ∬ ∴ ∵ ⊕ ⊗ ⊥ ∥ ∠ ° ′ ″ ‰ ℵ ℓ'])
section('Typography')
lines(['“Quotes” ‘single’ „low“ « guillemets » — em – en - hyphen … † ‡ § ¶ • № ™ © ®',
       '½ ¼ ¾ ⅓ ⅔ ⅛   x² y₃ H₂O 10⁻⁶   € £ ¥ ¢ ₹ ₽ ₩ ₺ ₿   ← → ↑ ↓ ↔ ⇐ ⇒ ⇔ ↵'])
section('Tables & terminals')
F = ImageFont.truetype(R, 30, layout_engine=L)
step = int(30 * 1.24)
box = ['┌────────────┬──────────┬──────────┐',
       '│ Constant   │ Symbol   │ Value    │',
       '╞════════════╪══════════╪══════════╡',
       '│ Planck     │ ℏ        │ 1.055e⁻³⁴│',
       '│ Fine str.  │ α        │ ≈ 1/137  │',
       '│ Euler      │ γ        │ 0.5772…  │',
       '└────────────┴──────────┴──────────┘']
for r in box:
    d.text((70, y), r, font=F, fill=ink); y += step
d.text((800, y - step * 6), '╭─ build ─────────────╮', font=F, fill=ink)
d.text((800, y - step * 5), '│ ████████████░░░░ 75%│', font=F, fill=ink)
d.text((800, y - step * 4), '╰─────────────────────╯', font=F, fill=ink)
d.text((800, y - step * 2), '▁▂▃▄▅▆▇█  ▖▗▘▝ ▀▄▌▐  ■□▲△●○◆◇✓✗', font=F, fill=ink)
y += 20
section('Code')
lines(['def mean(xs: list[float]) -> float:   # μ = Σx / n',
       '    return sum(xs) / len(xs) if xs else float("nan")   # 0O 1lI |'], feat=None)
lines(['if (α != β && x <= 0x1F) { return [a, b] -> {c}; }'], font=B)
im = im.crop((0, 0, W, y + 50))
im.save(os.path.join(ROOT, 'specimens/JasperaMono-academic-specimen.png'))
print(im.size)
