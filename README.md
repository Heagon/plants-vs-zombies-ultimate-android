# PvZ Ultimate (Essential) Android APK – English, Việt hóa & Chinese

Unofficial Plants vs. Zombies: Ultimate (`植物大战僵尸精华版` / `Bản Tinh Hoa`) Android APK downloads in English, Vietnamese (Việt hóa), and original Simplified Chinese (`CN-Raw`).

[Download APK](#downloads) · [Install guide](docs/INSTALL.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.cn.md) · [Credits & original sources](CREDITS.md#original-sources) · [Build history](CHANGELOG.md) · [All five PvZ games](https://heagon.github.io/plants-vs-zombies-fusion-android/?lang=en)

<div align="center">

<img src="assets/hero-en.svg" alt="Plants vs. Zombies: Ultimate — Android Edition" width="100%"/>

<br/>

<p>
  <a href="README.md"><img src="assets/lang-en-active.svg" alt="English" height="36"/></a>&nbsp;
  <a href="README.vi.md"><img src="assets/lang-vi.svg" alt="Bản Việt Hóa" height="36"/></a>&nbsp;
  <a href="README.cn.md"><img src="assets/lang-cn.svg" alt="简体中文" height="36"/></a>
</p>

<p>
  <a href="https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/tag/v2.4.3-B.0.4"><img src="https://img.shields.io/badge/Game%20Version-v2.4.3-2ea44f?style=flat-square" alt="v2.4.3"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/tag/v2.4.3-B.0.4"><img src="https://img.shields.io/badge/Release-B.0.4%20(EN--VI--ZH)-8957e5?style=flat-square" alt="Release B.0.4"/></a>
  <img src="https://img.shields.io/badge/Strings-3,116%20Localized-d29922?style=flat-square" alt="3,116 Strings"/>
  <img src="https://img.shields.io/badge/Fonts-18%20TTF%20VI-1f6feb?style=flat-square" alt="18 TTF Fonts"/>
  <img src="https://img.shields.io/badge/Arch-ARM64%20%2B%20x64-6e7681?style=flat-square" alt="ARM64 + x64"/>
</p>

</div>

---

<a id="downloads"></a>
## APK Downloads

Release `v2.4.3-B.0.4` updates the **All-in-One Multi-Language APK (`EN-VI-ZH`)** by replacing all remaining Spanish UI atlases (`140` sprites across Main Menu, Challenge Cards, Zombatar, and Loading/Battle UI + `4` standalone textures) and fixing `29` mixed/English strings in Vietnamese mode — switch cleanly between **English**, **Vietnamese (`Tiếng Việt`)**, **Simplified Chinese (`简体中文`)**, and **Traditional Chinese (`繁體中文`)** inside **Options → General → Language** (restart game to apply) while preserving save data over `B.0.3` / `B.0.2`. See the [installation & save-preservation guide](docs/INSTALL.md).

| Edition | App Name | Package File | Size | Download |
| :--- | :--- | :--- | :---: | :---: |
| **All-in-One (`EN / VI / ZH`)** · `B.0.4` ⭐ | `PvZ Ultimate` | `PvZ-Ultimate-2.4.3-EN-VI-ZH-B.0.4.apk` | `397.58 MiB` | [**Download EN-VI-ZH (`B.0.4`)**](https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/download/v2.4.3-B.0.4/PvZ-Ultimate-2.4.3-EN-VI-ZH-B.0.4.apk) |
| **English** · `B.0.2` | `PvZ Ultimate` | `PvZ-Ultimate-2.4.3-EN-B.0.2.apk` | `358.43 MiB` | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="Download EN"/>](https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/download/v2.4.3-B.0.2/PvZ-Ultimate-2.4.3-EN-B.0.2.apk) |
| **Vietnamese** · `B.0.2` | `PvZ Tinh Hoa` | `PvZ-Ultimate-2.4.3-VI-B.0.2.apk` | `378.37 MiB` | [<img src="assets/btn-dl-vi-stable.svg" height="30" alt="Download VI"/>](https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/download/v2.4.3-B.0.2/PvZ-Ultimate-2.4.3-VI-B.0.2.apk) |
| **Chinese Raw** · `B.0.2` | `植物大战僵尸 · 精华版` | `PvZ-Ultimate-2.4.3-CN-Raw-B.0.2.apk` | `357.96 MiB` | [<img src="assets/btn-dl-cn-stable.svg" height="30" alt="Download CN-Raw"/>](https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/download/v2.4.3-B.0.2/PvZ-Ultimate-2.4.3-CN-Raw-B.0.2.apk) |

### Verify Checksums (`SHA-256`)

| File | Exact Byte Size | SHA-256 Checksum |
| :--- | :---: | :--- |
| `PvZ-Ultimate-2.4.3-EN-VI-ZH-B.0.4.apk` | `416,890,493` | `9583dff5fd1982a7c4d3f559e038a57ddb5231c43e8e9b562160e675218a3d59` |
| `PvZ-Ultimate-2.4.3-EN-B.0.2.apk` | `375,844,477` | `accbf1293b794ce10c2b0d54cb7c9702e40ea548f4cdd681a999ac403f91d387` |
| `PvZ-Ultimate-2.4.3-VI-B.0.2.apk` | `396,754,554` | `a9b216f47007926358a56d1c4eb9f56aaa852c66c4d8017318cb7250521d7a6e` |
| `PvZ-Ultimate-2.4.3-CN-Raw-B.0.2.apk` | `375,352,954` | `212d9ae523e4b44a0dbe40959dfdef76253407dd2ebef1ea03dd49cec9db8e36` |

---

## Highlights & Engineering Coverage

- **100% Text Localization (`3,116 / 3,116` Keys):** Every Plant & Zombie Almanac entry, Crazy Dave dialogue, Adventure/Chinese/Mini-Game/Puzzle/Survival/Ultimate Original/Co-op/VS/Online menu, Shop item, Zen Garden prompt, Hero console, and Options screen is localized with `0` missing keys, `0` tag/placeholder mismatches, and `0` CJK leaks in both `EN` and `VI`.
- **Full Vietnamese TrueType Font Overhaul (`18` TTFs):** Replaced all 18 UI, HUD, Almanac, and Credits TrueType fonts in `VI` with `PvZ2_VH_Bold.ttf` and `NotoSans-Medium.ttf` (`0` missing Vietnamese diacritics).
- **Localized Vietnamese UI Artwork (`140` Atlas Sprites + `12` NoAtlas PTX Textures):** Rebuilt Main Menu tombstones/woodsigns, Challenge cards, Zombatar UI, Loading/Battle prompts, `PVZ_LOGO` (*"Bản Tinh Hoa"*), `ZOMBIENOTE*`, and `ZOMBIESWON.PTX` cleanly inside `assets/main.rsb` (zero Spanish artwork remaining).
- **Real-Device Verified (`TECNO LG8n`, `arm64-v8a`):** Tested across Title, Main Menu, Options, Help Note, Adventure Mode, Chinese Levels, More Games (Mini-Games / Puzzle / Survival), Ultimate Original, live battle gameplay, and in-place `EN` → `VI` → `CN-Raw` switching with save preservation.

---

## Screenshots (Real Device Verification)

| Vietnamese Title (`VI`) | Vietnamese Almanac (`VI`) | Chinese Worlds (`VI`) |
| :---: | :---: | :---: |
| <img src="screenshots/vi_01_title.png" alt="VI Title" width="280"/> | <img src="screenshots/vi_09_almanac.png" alt="VI Almanac" width="280"/> | <img src="screenshots/vi_05_chinese.png" alt="VI Chinese Worlds" width="280"/> |
| **Live Mini-Game (`VI`)** | **Vietnamese Options (`VI`)** | **English Main Menu (`EN`)** |
| <img src="screenshots/vi_10_battle.png" alt="VI Battle" width="280"/> | <img src="screenshots/vi_03_options.png" alt="VI Options" width="280"/> | <img src="screenshots/en_02_menu.png" alt="EN Menu" width="280"/> |

---

## Documentation

- [Installation, Language Switching & Save Preservation Guide](docs/INSTALL.md)
- [Build History & Changelog](CHANGELOG.md)
- [Full Credits & Copyright Disclaimer](CREDITS.md)
- [Build Scripts (`tools/`) & Vietnamese Strings (`translations/LAWNSTRINGS_VI.TXT`)](tools/)

---

## Credits & Copyright Notice

- **Original Creators:** **萌新迎风听雨 (YingFengTingYu)** (<https://space.bilibili.com/411256864>), official portal <https://ultimate.yingfengtingyu.com/>, official GitHub <https://github.com/YingFengTingYu>, and collaborators listed in [`CREDITS.md`](CREDITS.md).
- **Vietnamese Localization, English Polish & Android Packaging:** **Heagon** (<https://github.com/Heagon>).
- **Trademark Disclaimer:** *Plants vs. Zombies* is a trademark of **PopCap Games / Electronic Arts**. This project is strictly a **free, non-commercial fan localization** — never pay for APKs anywhere. See [`CREDITS.md`](CREDITS.md) for full acknowledgments.
