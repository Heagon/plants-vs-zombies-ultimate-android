# Credits & Copyright Notice / Ghi Công Tác Giả & Bản Quyền

---

<a id="original-sources"></a>
## Nguồn chính chủ / Original sources / 原作者与来源

- [萌新迎风听雨 (YingFengTingYu) · Bilibili Space (Tác giả gốc / Lead Creator)](https://space.bilibili.com/411256864)
- [PvZ Ultimate Official Website / Trang chủ chính thức (ultimate.yingfengtingyu.com)](https://ultimate.yingfengtingyu.com/)
- [YingFengTingYu · Official GitHub Profile](https://github.com/YingFengTingYu)
- [PvZ_Ultimate_Localization · Official Localization Repo](https://github.com/YingFengTingYu/PvZ_Ultimate_Localization)
- [PvZ_Ultimate_ResPack · Official Resource Pack Repo](https://github.com/YingFengTingYu/PvZ_Ultimate_ResPack)
- [Official Quark Release Folder (v2.4.3)](https://pan.quark.cn/s/6b9d0fa71450)
- [Plants vs. Zombies · EA / PopCap](https://www.ea.com/games/plants-vs-zombies)
- [Heagon · bản dịch tiếng Việt & đóng gói Android / Android localization & packaging](https://github.com/Heagon)

**Nguồn font / Font provenance.** The original game embeds `Noto Sans CJK` (OFL) and `GNU Unifont` (OFL). The Vietnamese build additionally embeds `NotoSans-Medium.ttf` (SIL OFL 1.1, license included at `assets/licenses/NotoSans-OFL.txt`) and the community PvZ cartoon font `PvZ2_VH_Bold.ttf` (whose upstream redistribution terms have not been independently verified). Nguồn và quyền phân phối lại của tệp font cộng đồng `PvZ2_VH_Bold.ttf` chưa được xác minh độc lập.

### Quyền sử dụng / Rights and permissions / 权利与许可

Đây là bản Việt hóa và đóng gói Android không chính thức do cộng đồng thực hiện. Toàn bộ thương hiệu, mã nguồn trò chơi, tài nguyên gốc, nội dung do nhóm phát triển **植物大战僵尸精华版 (PvZ Ultimate)** xây dựng và các thư viện bên thứ ba thuộc quyền sở hữu của các chủ thể tương ứng. Việc dẫn nguồn và phát hành miễn phí không thay thế quyền phân phối lại tệp APK hay tài nguyên. Nếu tác giả gốc hoặc chủ sở hữu bản quyền cần đính chính ghi công hoặc yêu cầu gỡ bỏ, vui lòng [liên hệ qua GitHub Issues](https://github.com/Heagon/plants-vs-zombies-ultimate-android/issues).

This is an unofficial Android fan localization and packaging repository. Game assets, code, trademarks, and third-party materials remain the property of their respective rights holders. Attribution and free distribution do not grant a redistribution license. Review the upstream creator's terms and the [EA policy for Plants vs. Zombies mods](https://help.ea.com/en/articles/plants-vs-zombies/mod-policy/) before redistributing game files.

本项目是非官方 Android 本地化与打包发布页。商标、游戏程序、素材及第三方内容的权利归各自权利人所有。署名与免费发布并不等同于获得再分发许可。如原作者或权利人需要补充署名或提出下架请求，请通过 [GitHub Issues](https://github.com/Heagon/plants-vs-zombies-ultimate-android/issues) 联系。

---

## 1. Original Fan-Game Creators (Tác Giả Gốc)

This repository distributes **unofficial free English, Vietnamese (Việt hóa), and unified-signature Original Chinese (`CN-Raw`) Android builds** of **Plants vs. Zombies: Ultimate** (`植物大战僵尸精华版` / `PvZ Essential` / `Bản Tinh Hoa`, v2.4.3).

All original gameplay systems, cross-platform WindEngine/.NET NativeAOT runtime, integrated official-edition worlds (Great Wall, Journey to the West, Dragon Palace, NDS/Console/Mini-Game exclusives, Tieba levels, Hero mode, Co-op/VS, Online levels), art, music, and updates belong to their original creators:

- **萌新迎风听雨 (YingFengTingYu)** — Lead Creator & Developer of `植物大战僵尸精华版` (PvZ Ultimate)
  - Official Bilibili Space: <https://space.bilibili.com/411256864>
  - Official Website: <https://ultimate.yingfengtingyu.com/>
  - Official GitHub: <https://github.com/YingFengTingYu>
- **YC_Nut / yc_xiaoxuan** & the **PvZ Ultimate Development & Localization Contributors** — collaborators, portal maintainers, artists, and community translators credited in the official game credits and [`PvZ_Ultimate_Localization`](https://github.com/YingFengTingYu/PvZ_Ultimate_Localization).

---

## 2. Vietnamese Localization, English Polish & Android Packaging

- **Localization, Typography, Texture Reconstruction, RSB Patching & Release Packaging:** **Heagon** (<https://github.com/Heagon>)
- Scope (`v2.4.3`):
  - **Vietnamese (`VI`):** 100% Vietnamese translation across all `3,116` `LawnStrings` keys (`LAWNSTRINGS_VI.TXT`), injected across all 4 locale slots so the VI APK launches in Vietnamese on every Android device regardless of system language.
  - **Typography (`VI`):** Full Vietnamese TrueType font replacement (`PvZ2_VH_Bold.ttf` + `NotoSans-Medium.ttf`, 0 missing Vietnamese diacritics) across all 18 UI, HUD, Almanac, and Credits TTF fonts.
  - **Localized UI Textures (`VI`):** Rebuilt 8 standalone NoAtlas PTX textures (`PVZ_LOGO` *"Bản Tinh Hoa"*, `ZOMBIENOTE1..4`, `ZOMBIEFINALNOTE`, `ZOMBIENOTEHELP`, `CREDITS_ZOMBIENOTE`) inside `assets/main.rsb`.
  - **English (`EN`):** Polished all `3,116` official English strings (eliminating residual CJK leak -> `0` CJK leaks) with clean unified release packaging.
  - **Chinese Raw (`CN-Raw`):** Preserves the exact official `main.rsb` byte-for-byte, signed with Heagon's unified release keystore so players can switch `CN-Raw` ↔ `EN` ↔ `VI` in-place while preserving saves.

---

## 3. Open-Source Libraries & Tooling

- **Upstream Game Engine & Embedded Third-Party Notices:** `WindEngine`, `MonoGame`, `.NET NativeAOT`, `ZstdSharp`, `BasisUniversal`, `SDL2`, `libopenmpt`, `Lua-CSharp`, `Spine Runtimes`, `Noto Sans CJK` (OFL), `GNU Unifont` (OFL) — full upstream license texts remain preserved inside `assets/licenses/` in every APK.
- **Localization & Packaging Tools:** Python 3.14 (`compression.zstd`), **[Pillow](https://python-pillow.org/)**, **[NumPy](https://numpy.org/)**, **[fontTools](https://github.com/fonttools/fonttools)**, **[uber-apk-signer](https://github.com/patrickfav/uber-apk-signer)**, **`NotoSans-Medium.ttf`** (SIL OFL 1.1), and **`PvZ2_VH_Bold.ttf`**.

---

## 4. Trademark & Non-Commercial Disclaimer

- **Plants vs. Zombies** and all related franchise characters, plants, zombies, and base game assets are trademarks and copyrights of **PopCap Games, Inc. / Electronic Arts Inc.**
- This project is a **100% free, non-commercial, fan-made localization**. It contains **no ads, no paywalls, no telemetry, and no monetization**.
- Never pay for APK files anywhere. Always verify downloads against official creator channels and the SHA-256 checksums published in GitHub Releases.
