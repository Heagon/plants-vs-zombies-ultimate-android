# Changelog

All notable releases of **Plants vs. Zombies: Ultimate Android APK (EN / VI / CN-Raw)** are documented here. Every build gets its own dedicated GitHub Release and tag (`v<GameVersion>-B.<major>.<minor>`); older release APKs are never overwritten.

---

## [`v2.4.3-B.0.4`](https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/tag/v2.4.3-B.0.4) — Full Vietnamese Artwork & String Cleanup (`All-in-One EN / VI / ZH`)

### Fixed (`VI`)
- **Replaced Remaining 4 Spanish Image Packets (`tools/build_vi_atlases.py`, `translations/vi-vn/images/600`):**
  - Replaced all **140 atlas sprites** (`DelayLoad_MainMenu_600_ESES`, `DelayLoad_ChallengeScreen_600_ESES`, `DelayLoad_Zombatar_600_ESES`, `LoadingImages_600_ESES`) and **4 standalone NoAtlas PTX textures** (`IMAGE_SELECTORSCREEN_ACHIEVEMENTS_BG.PTX`, `INTRO_GOLD_INGOTS.PTX`, `INTRO_GOLD_INGOTS_2.PTX`, `ZOMBIESWON.PTX`) in the `ESES` locale slot while keeping `ENUS`, `ZHCN`, and `ZHTW` byte-identical.
- **Fixed Remaining 29 Mixed / English Strings (`translations/vi_b04_fixes.json`, `tools/audit_vi_apk.py`):**
  - Eliminated residual English/Spanish carryovers across menu titles, baseball prompts, and minigame labels; audited all `3,116` Vietnamese keys (`0` unresolved strings, `0` CJK leaks).
- **Build Reliability (`tools/build_ultimate.py`):** Published signed APKs with `open(..., "xb")` + `shutil.copyfileobj` to inherit Windows output permissions cleanly.
- **Hardware QA Verified (`TECNO LG8n`, Android 12):** Verified Splash, Title, Main Menu (`TẠO ZOMBIE`, `XẾP HẠNG`, `MÀN TRUNG QUỐC`, `CHẾ ĐỘ KHÁC`, `MÀN TỰ SÁNG TÁC`), Options (`Ngôn Ngữ: Tiếng Việt`), Zombatar, Achievements (`RẦM!`), Stage grid, and Stage 1-1 live gameplay & pause menu with zero Spanish text or textures remaining. ([Release Notes](RELEASE_NOTES-2.4.3-B.0.4.md))

### Release Artifacts (`SHA-256`)

- `PvZ-Ultimate-2.4.3-EN-VI-ZH-B.0.4.apk` (`416,890,493` B) — `9583dff5fd1982a7c4d3f559e038a57ddb5231c43e8e9b562160e675218a3d59`

---

## `v2.4.3-B.0.3` — All-in-One Multi-Language APK (`EN` / `VI` / `ZH-CN` / `ZH-TW`)

### Added
- **Single-APK In-Game Language Switching (`PvZ-Ultimate-2.4.3-EN-VI-ZH-B.0.3.apk`):**
  - Switch directly between **English**, **Vietnamese (`Tiếng Việt`)**, **Simplified Chinese (`简体中文`)**, and **Traditional Chinese (`繁體中文`)** in **Options → General → Language** (takes effect after restarting the game) without downloading or installing separate APKs.
  - Repurposes the `ESES` locale slot inside `assets/main.rsb` for 100% Vietnamese (`3,116 / 3,116` keys, `18` calibrated StbTrueType Vietnamese TTF fonts, and `8` Vietnamese NoAtlas PTX textures resized to exact `ESES` RSB dimensions) while keeping `ENUS`, `ZHCN`, and `ZHTW` native strings, fonts, and artwork intact.
  - Localized the Vietnamese option label cleanly per locale font (`Vietnamese` in EN, `越南语` in ZH-CN, `越南語` in ZH-TW, `Tiếng Việt` in VI) to prevent tofu glyphs in any language.
  - Shares the exact same package ID (`com.ultimate.pvz`), `versionCode`, and Heagon release certificate as `B.0.2` for save-safe in-place upgrades.
- **Hardened RSB Patcher (`tools/rsb_patcher.py`, `tools/build_ultimate.py`):**
  - Added zero-silent-skip assertions for RSG groups and `p0`/`p1` trie paths, plus `verify_rsb()` integrity verification (4 KiB RSG alignment, mirrored RSG headers, AutoPool sizes, and byte-for-byte equality for untouched RSGs).

### Real-Device Verification (`TECNO LG8n`, `arm64-v8a` — 2 Full Rounds)
- Verified `adb install -r` save preservation (`Carrotillery!` profile intact across installs and all language switches), full `EN → VI → ZH-CN → ZH-TW → VI` switching cycle, Title (`Bản Tinh Hoa` / `Ultimate` / `精华版` / `精華版`), Options, Save Data tab, Adventure Level 1-1 live gameplay, and `0` fatal crashes in `adb logcat`.
- Note: In the All-in-One APK, the Vietnamese mode reuses the `ESES` slot, so baked Main Menu tombstone artwork retains the slot's original atlas to guarantee pixel-perfect UV alignment; players who want fixed-VI with English tombstones can continue using `v2.4.3-B.0.2`.

---

## `v2.4.3-B.0.2` — Calibrated Vietnamese Typography, Almanac Fit & UI Polish

### Fixed & Improved (`VI`)
- **Calibrated Vietnamese TTF Font Metrics (`build_vi_fonts.py`):** Tuned `hhea` / `OS/2` (`ascent`, `descent`, `lineGap`, `USE_TYPO_METRICS`) and `unitsPerEm` across all 5 Vietnamese TrueType font roles (`vi_briannetod_body`, `vi_dwarventodcraft`, `vi_houseofterror`, `vi_briannetod_title`, `vi_continuum_pico`) to eliminate oversized line spacing (`lineGap` 399 → 0–20) so Almanac descriptions, dialogs, and Options rows display cleanly with ~45% more visible text capacity.
- **Almanac Touch-Scroll Verified (`AlmanacDescriptionScrollView`):** Verified on Tecno hardware that long Plant & Zombie Almanac descriptions (e.g., Dr. Zomboss, Endless/Tieba plants) scroll smoothly via vertical touch-drag directly inside the description box.
- **Options & Button Label Fixes:**
  - Fixed `Options → General → Language` displaying `Tiếng Anh` in the `VI` build → now displays **`Tiếng Việt`**.
  - Fixed mid-word wrap in `Options → Save Data` (`Định dạng dữ liệu hồ s / ơ` → **`Định dạng hồ sơ`**, **`Định dạng màn`**).
  - Shortened Almanac button (`MỤC LỤC SỔ TAY` → **`MỤC LỤC`**), `Tiếp Tục Chơi`, `Ở trên`, and `Tay Zombie` for clean button fit.

---

## `v2.4.3-B.0.1` — Initial Three-Edition Release (`EN`, `VI`, `CN-Raw`)

Based on official upstream **`2.4.3_Android.apk`** (`372,510,310` bytes, SHA-256 `c9828c060d4141da6df752f9eba38279522f51d81ede9bc4ffe861e405faee7e`) by **萌新迎风听雨 (YingFengTingYu)** (<https://space.bilibili.com/411256864>, <https://ultimate.yingfengtingyu.com/>).

### Added & Localized
- **Vietnamese Edition (`PvZ-Ultimate-2.4.3-VI-B.0.1.apk`, launcher label `PvZ Tinh Hoa`):**
  - 100% Vietnamese translation of all `3,116 / 3,116` `LawnStrings` keys (`LAWNSTRINGS_VI.TXT`) covering every Plant & Zombie Almanac entry, Crazy Dave dialogue, Adventure/Chinese/Mini-Game/Puzzle/Survival/Ultimate Original/Co-op/VS/Online menus, Shop, Zen Garden, Hero console, Achievements, and Options.
  - Full Vietnamese TrueType font overhaul (`PvZ2_VH_Bold.ttf` + `NotoSans-Medium.ttf`, 0 missing Vietnamese diacritics) across all 18 UI, HUD, Almanac, and Credits TTF fonts (`LoadingFonts_Fonts_600_*`, `LoaderBarFont_Fonts_600_*`, `DelayLoad_Credits_Fonts_600_*`).
  - Localized 8 standalone NoAtlas UI textures (`PVZ_LOGO` *"Bản Tinh Hoa"*, `ZOMBIENOTE1..4`, `ZOMBIEFINALNOTE`, `ZOMBIENOTEHELP`, `CREDITS_ZOMBIENOTE`) inside `assets/main.rsb` with RSG per-row filter table zeroing for pixel-perfect RGBA8888 rendering.
  - Injected Vietnamese across all 4 locale slots so the VI APK launches 100% in Vietnamese regardless of Android system language.
- **English Edition (`PvZ-Ultimate-2.4.3-EN-B.0.1.apk`, launcher label `PvZ Ultimate`):**
  - Polished all `3,116` official English strings, fixing the residual CJK leak in `MINI_NORTHWEST_SEA_LOONG_KING_DESCRIPTION` (`0` CJK leaks remaining).
- **Chinese Raw Edition (`PvZ-Ultimate-2.4.3-CN-Raw-B.0.1.apk`, launcher label `植物大战僵尸 · 精华版`):**
  - Preserves official `assets/main.rsb` byte-for-byte with Heagon's unified release signing certificate so players can switch `CN-Raw` ↔ `EN` ↔ `VI` in-place while keeping save data.

### Real-Device Verification (`TECNO LG8n`, `arm64-v8a`)
- Verified fresh install, in-place switching (`EN` → `VI` → `CN-Raw`) with save preservation, title screen, Main Menu, Options, Adventure Mode, Chinese Levels, More Games (Mini-Games / Puzzle / Survival), Ultimate Original, Help Note, and live gameplay.

### Credits & Attribution
- Original creators: **萌新迎风听雨 (YingFengTingYu)** (<https://space.bilibili.com/411256864>), official portal <https://ultimate.yingfengtingyu.com/>, and contributors in [`CREDITS.md`](CREDITS.md).
- Trademark notice: *Plants vs. Zombies* is a trademark of **PopCap Games / Electronic Arts**. Free, non-commercial fan localization.
