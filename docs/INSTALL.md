# Installation, Language Switching & Troubleshooting Guide

> **Plants vs. Zombies: Ultimate (`植物大战僵尸精华版` / `Bản Tinh Hoa`) — Android v2.4.3**

---

## 1. Which APK Should I Download?

| Edition | Build | APK | Launcher label |
| :--- | :--- | :--- | :--- |
| **Vietnamese (VI)** | `B.0.2` | `PvZ-Ultimate-2.4.3-VI-B.0.2.apk` | `PvZ Tinh Hoa` |
| **English (EN)** | `B.0.2` | `PvZ-Ultimate-2.4.3-EN-B.0.2.apk` | `PvZ Ultimate` |
| **Original Simplified Chinese (CN-Raw)** | `B.0.2` | `PvZ-Ultimate-2.4.3-CN-Raw-B.0.2.apk` | `植物大战僵尸 · 精华版` |

Use the [README download table](../README.md#downloads) to download the APK for your language.

---

## 2. Fresh Install

1. Download your preferred APK (`VI`, `EN`, or `CN-Raw`) from the [GitHub Release](https://github.com/Heagon/plants-vs-zombies-ultimate-android/releases/tag/v2.4.3-B.0.2).
2. Open the `.apk` file on your Android device (**Android 7.0+**, `arm64-v8a` or `x86_64`).
3. If prompted, allow **Install unknown apps** for your file manager or browser.
4. Launch **`PvZ Tinh Hoa`** / **`PvZ Ultimate`** / **`植物大战僵尸 · 精华版`**.
   - In **`CN-Raw`**, if your Android system language is English or Vietnamese, the game may auto-select English on first boot; open **Options → General → Language → 简体中文** to switch to Simplified Chinese at any time.
   - In **`VI`**, all 4 locale slots are localized to Vietnamese, so it launches in 100% Vietnamese regardless of your phone's system language.

---

## 3. Updating In Place and Keeping Your Save

All three APKs (`VI`, `EN`, `CN-Raw`) share the exact same package ID (`com.ultimate.pvz`), Heagon's unified release signing certificate, and Android `versionCode`.

1. Close the game. If you want an extra backup, copy `/Android/data/com.ultimate.pvz/files/docs/userdata/` (or use **Options → Save Data → Export Save** in-game).
2. Leave the current Heagon-signed app installed. Open the target APK and choose **Update**, or run `adb install -r <file>.apk`.
3. Launch the game and verify your profile and progress load intact.

> [!IMPORTANT]
> An original APK downloaded directly from 萌新迎风听雨's Quark folder is signed with the upstream creator's key and cannot be updated in-place over Heagon's builds (or vice versa). Export your save via **Options → Save Data** first, uninstall the previous build, install the new build, and re-import your save.

---

## 4. Troubleshooting

- **Update popup ("New version 2.5.x is available"):**  
  Tap **No** (**Không**) to continue playing `v2.4.3` normally.
- **Checksums mismatch / Install parse error:**  
  Re-download the `.apk` and verify its `SHA-256` against the checksum table in `README.md` or the GitHub Release notes.
- **Touch / Controller / Display scaling on tall phone screens:**  
  Open **Options → Display** (Cài đặt → Hiển thị) to adjust aspect ratio, full-screen stretch, or vibration feedback.
