# 자모 DROP — Hangul Drop

**Language / 言語 / 언어: [English](README.en.md) | [日本語](README.md) | [한국어](README.ko.md)**

**[▶ Play the game](https://keides2.github.io/hangul-drop-site/)** | **[Independent-tool evidence: CodeQL / ZAP (12 warning categories; Japanese)](INDEPENDENT_SECURITY_CHECKS.md)** | [Self-assessment](SECURITY_AUDIT.md)

Hangul Drop is a mobile-friendly falling-block puzzle game. Arrange Korean letters (*jamo*: consonants, vowels and final consonants, or *batchim*) to form syllables. It runs in a web browser; no installation or account is required.

## New to Hangul? Consonants, vowels, and batchim

In Hangul, **an initial consonant and a vowel form a syllable**. You can also add a final consonant below it. This final consonant is called **batchim**.

| Type | Jamo used in this game |
| --- | --- |
| **Consonants** | ㄱ, ㄴ, ㄷ, ㄹ, ㅁ, ㅂ, ㅅ, ㅇ, ㅈ, ㅋ, ㅎ |
| **Vowels** | ㅏ, ㅓ, ㅗ, ㅜ, ㅡ, ㅣ |
| **Batchim (final consonants)** | ㄱ, ㄴ, ㄷ, ㄹ, ㅁ, ㅂ, ㅅ, ㅇ, ㅈ, ㅋ, ㅎ |

**Batchim is not a different kind of block.** It is the name for a consonant used at the bottom of a syllable.

### Start with two jamo

| Consonant + vowel | Syllable | Approximate romanization |
| --- | --- | --- |
| ㅋ + ㅏ | **카** | ka |
| ㄷ + ㅜ | **두** | du |
| ㅅ + ㅏ | **사** | sa |

Place **ㅏ, ㅓ, or ㅣ to the right** of the consonant, and **ㅗ, ㅜ, or ㅡ below** it. A valid two-jamo combination earns **100 points**.

### Then add a batchim

| Consonant + vowel + batchim | Syllable | Approximate romanization |
| --- | --- | --- |
| ㅋ + ㅏ + ㄴ | **칸** | kan |
| ㄷ + ㅜ + ㄱ | **둑** | duk |
| ㅅ + ㅏ + ㄴ | **산** | san |

A two-jamo syllable stays on the board for **two more block landings**. Add a batchim beneath it during that time for **another 200 points**. Otherwise, it is displayed after those landings, then cleared. The board-clear wait is about 0.9 seconds (about 0.7 seconds for a three-jamo syllable); only the completed-syllable pop-up stays a little longer. A syllable completed on the bottom row, with no room for a batchim, clears without waiting.

*Pronunciations are only approximate. The game uses simplified placement and collision rules.*

## How to play

- Place an initial consonant and a vowel in the correct relative positions to form a syllable and earn **100 bonus points**. A vowel may nest one grid cell into an empty notch of a consonant if their occupied cells do not overlap. The falling and NEXT jamo are labeled as consonant or vowel.
- A completed two-jamo syllable **glows yellow** and remains available for **two further block landings**, with the remaining turns shown on screen. Add a final consonant below it during that time to earn **another 200 points**. If not extended, the pair is shown before clearing (**it does not clear immediately after first formation**). A pair completed on the bottom row, with no room for a batchim, clears without waiting.
- The completed-syllable pop-up remains briefly after clearing, and when supported by the device, the browser can pronounce it in Korean. Difficulty cannot be changed during play; change it while paused, before starting, or after game over.
- Clear a horizontal row by filling at least **13 of 16 cells**. Pieces may fall again and trigger combinations.
- Use **NEXT Skip** up to three times per game to replace the upcoming jamo.

**Understanding the score:** The +100 / +200 bonuses above apply at **LEVEL 1**. Each six cleared rows increases your level by one, and syllable bonuses are multiplied by the level when earned. At **LEVEL 2**, a two-jamo syllable earns **+200**, followed by **+400** if you add a batchim (total **+600** if both occur at level 2). Forming all three jamo at once earns +300 at level 1 or +600 at level 2. When multiple syllables form simultaneously, the on-screen bonus shows their **combined total**. Hard-drop and row-clear points are added separately.

**Controls:** On mobile, use the on-screen controls or swipe the board. On a keyboard, use arrow keys, Space (hard drop), `S` (skip NEXT) and `P` (pause). `♪` toggles sound effects, while `🔊` toggles Korean speech.

## A note about learning Hangul

Vertical vowels must appear on the right of the initial consonant, horizontal vowels below it, and a final consonant below the syllable. The game tolerates small alignment errors for playability: it is **not a definitive reference for Korean orthography or syllable composition**.

**You may place batchim first.** For example, stacking `ㅂ` (bottom), `ㅜ` (middle), and `ㅁ` (top) can form **뭅** if their occupied cells do not collide. The downward stroke of `ㅜ` can fit into a one-cell empty notch in `ㅂ`. Batchim **does not** have to land after the initial two-jamo syllable is detected.

By contrast, `ㅓ` placed **directly below** `ㅇ` does not form `어`; a vertical vowel belongs **to the right**. A one-cell vertical offset on the right (e.g., `ㄱ＋ㅓ＝거`) is allowed when there is no collision or competing syllable.

## Privacy and security

The game runs from **one HTML file**, without external JavaScript libraries, advertisements or analytics. Only the high score is stored locally in the browser's `localStorage`.

A limited source-code inspection and local browser runtime check did not find calls to external network APIs, recognizable embedded credentials or outbound requests during the tested actions. **These are self-assessment results, not independent certification or proof that the site has no vulnerabilities.** GitHub Pages hosting logs, security response headers, and the device's speech-synthesis service are outside the scope of those checks.

**CSP is now enforced by an HTML meta policy:** only SHA-256-matched JavaScript and CSS may run, while unexpected external connections and injected scripts are blocked. Browser gameplay and injection-blocking tests passed. A repeat ZAP scan reported **56 PASS rules, 12 warning categories and 0 FAIL rules** (before CSP: 55 / 13 / 0). Some anti-clickjacking and hosting-level warnings remain; **this does not prove that the site is vulnerability-free**. See the [scanner evidence and limitations](INDEPENDENT_SECURITY_CHECKS.md) and [self-assessment](SECURITY_AUDIT.md).

## Code and development

- Public game: <https://keides2.github.io/hangul-drop-site/>
- Game source: `index.html`; no build system or package installation is required.
- Source checks: `python3 tests/security_audit.py`; CSP hash check: `python3 tools/csp_hashes.py --check`.
- Optional browser smoke test: `python3 tests/browser_security_smoke.py` (requires Playwright and Chromium).
- This public repository started with a fresh Git history; the original private development history has not been imported.

**License:** No open-source license is granted at present. Public access to source code does not imply permission to redistribute or reuse it.
