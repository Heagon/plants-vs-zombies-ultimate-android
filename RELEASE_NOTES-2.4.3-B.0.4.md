# PvZ Ultimate (Essential / 植物大战僵尸精华版) v2.4.3 — Build `B.0.4` (All-in-One `EN` · `VI` · `ZH-CN` · `ZH-TW`)

**Upstream Source:** Official `2.4.3_Android.apk` (`372,510,310` bytes, SHA-256 `c9828c060d4141da6df752f9eba38279522f51d81ede9bc4ffe861e405faee7e`) by **萌新迎风听雨 (YingFengTingYu)**.

---

## What's Fixed in `B.0.4` · Khắc Phục Toàn Bộ Tiếng Tây Ban Nha Trên Bản `B.0.4`

- **Replaced Remaining Spanish UI Image Groups in Vietnamese (`ESES` slot, `build_vi_atlases.py`, `translations/vi-vn/images/600`):**
  - Rebuilt **4 packed PTX atlas packets (`140` localized Vietnamese sprites)** + **4 standalone NoAtlas PTX textures** inside `assets/main.rsb`:
    - `DelayLoad_MainMenu_600_ESES` (`42` sprites: *TẠO ZOMBIE*, *XẾP HẠNG*, *MÀN TRUNG QUỐC*, *CHẾ ĐỘ KHÁC*, *MÀN TỰ SÁNG TÁC*, *THÀNH TÍCH*, *TÙY CHỌN*, *TRỢ GIÚP*, *THOÁT*, *Cùng chơi*, plus `IMAGE_SELECTORSCREEN_ACHIEVEMENTS_BG.PTX`).
    - `DelayLoad_ChallengeScreen_600_ESES` (`4` challenge/mode cards).
    - `DelayLoad_Zombatar_600_ESES` (`42` sprites: *TẠO ZOMBIE CỦA BẠN*, *CHÂN DUNG*, *ẢNH ĐẠI DIỆN*, *Xong*, *Menu Chính*, category tabs).
    - `LoadingImages_600_ESES` (`52` sprites: countdown/wave banners, shop, almanac, hero upgrades + `INTRO_GOLD_INGOTS*.PTX` & `ZOMBIESWON.PTX`).
- **Fixed Remaining Mixed/English `LAWNSTRINGS_ES.TXT` Entries (`29` keys in `translations/vi_b04_fixes.json`):**
  - Audited all `3,116` Vietnamese keys (`tools/audit_vi_apk.py`) with zero missing keys, zero tag mismatches, zero CJK leaks, and zero leftover Spanish/English phrases across menu labels, baseball prompts, and minigame labels.
- **100% Save-Safe In-Place Upgrade (`adb install -r`):** Same package ID (`com.ultimate.pvz`), `versionCode`, and unified signing certificate as `B.0.3` / `B.0.2`.
- **Hardware QA Verified (`TECNO LG8n`, Android 12):** Verified Splash (`Bản Tinh Hoa` / `ĐANG TẢI...`), Title (`CHẠM ĐỂ BẮT ĐẦU!`), Main Menu (`TẠO ZOMBIE`, `XẾP HẠNG`, `MÀN TRUNG QUỐC`, `CHẾ ĐỘ KHÁC`, `MÀN TỰ SÁNG TÁC`), Options (`Ngôn Ngữ: Tiếng Việt`), Zombatar (`TẠO ZOMBIE CỦA BẠN`), Achievements (`THÀNH TÍCH`, `BÙM KHOAI! / RẦM!`), Adventure stage grid, and Stage 1-1 gameplay + pause menu (`Menu Chính`, `Chơi Lại Màn`, `Quay Lại`) — zero Spanish text or textures remain.

---

## APK Download & Checksum (`SHA-256`)

| Edition | App Name | File | Exact Byte Size | SHA-256 |
| :--- | :--- | :--- | :---: | :--- |
| **All-in-One (`EN / VI / ZH`) · `B.0.4`** | `PvZ Ultimate` | `PvZ-Ultimate-2.4.3-EN-VI-ZH-B.0.4.apk` | `416,890,493` (`397.58 MiB`) | `9583dff5fd1982a7c4d3f559e038a57ddb5231c43e8e9b562160e675218a3d59` |

> Dedicated single-edition APKs (`VI`, `EN`, `CN-Raw`) remain permanently available in immutable release [`v2.4.3-B.0.2`](https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/tag/v2.4.3-B.0.2).

---

## Credits & Copyright Notice

- **Full Credits & Official Sources:** [`CREDITS.md`](https://github.com/Heagon/plants-vs-zombies-ultimate-android/blob/main/CREDITS.md)
- **Original Creators:** **萌新迎风听雨 (YingFengTingYu)** (<https://space.bilibili.com/411256864>), official website <https://ultimate.yingfengtingyu.com/>, official GitHub <https://github.com/YingFengTingYu>, official localization repo [`PvZ_Ultimate_Localization`](https://github.com/YingFengTingYu/PvZ_Ultimate_Localization), and contributors listed in [`CREDITS.md`](https://github.com/Heagon/plants-vs-zombies-ultimate-android/blob/main/CREDITS.md).
- **Vietnamese Localization, English Polish & Android Packaging:** **Heagon** (<https://github.com/Heagon>).
- **Open-Source Tooling:** `WindEngine`, `MonoGame`, `.NET NativeAOT`, Python (`compression.zstd`), [Pillow](https://python-pillow.org/), [NumPy](https://numpy.org/), [fontTools](https://github.com/fonttools/fonttools), [uber-apk-signer](https://github.com/patrickfav/uber-apk-signer), `NotoSans-Medium.ttf` (SIL OFL 1.1).
- **Trademark & Non-Commercial Disclaimer:** *Plants vs. Zombies* is a trademark of **PopCap Games, Inc. / Electronic Arts Inc.** (<https://www.ea.com/games/plants-vs-zombies>). Strictly a **100% free, non-commercial fan localization** — never pay for APKs anywhere.
