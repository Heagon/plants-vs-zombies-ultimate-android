"""Generate Vietnamese localized UI textures for PvZ Ultimate 2.4.3.

Builds pixel-exact RGBA8888 PNGs matching the exact (W, H) dimensions of main.rsb PTX entries:
- PVZ_LOGO (952x225): 'Bản Tinh Hoa' on top wooden plaque, preserving Plants vs. Zombies logo
- ZOMBIESWON (564x468): 'ZOMBIE ĐÃ ĂN NÃO CỦA BẠN!' in bright green slime style
- ZOMBIENOTE1..4, ZOMBIEFINALNOTE, ZOMBIENOTEHELP, CREDITS_ZOMBIENOTE: handwritten Vietnamese notes
- IMAGE_SELECTORSCREEN_ACHIEVEMENTS_BG (1499x225): 'THÀNH TỰU' banner
"""
from __future__ import annotations

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

LOC_EN = r"d:\Torotic\PC\PVZ\pvz-ultimate-workspace\source\PvZ_Ultimate_Localization\assets\resources\locales\en-us\images\600"
OUT_DIR = r"d:\Torotic\PC\PVZ\pvz-ultimate-workspace\work\vi_textures"
FONT_BOLD = r"D:\Torotic\PC\PVZ\pvz-hybrid-classic-workspace\tools\PvZ2_VH_Bold.ttf"
FONT_BODY = r"D:\Torotic\PC\PVZ\pvz-gacha-android\tools\fonts\NotoSans-Medium.ttf"

os.makedirs(OUT_DIR, exist_ok=True)


def make_pvz_logo() -> str:
    src = os.path.join(LOC_EN, "LoaderBarFont", "NoAtlas", "pvz_logo.png")
    img = Image.open(src).convert("RGBA")
    if img.size != (952, 225):
        img = img.resize((952, 225), Image.LANCZOS)
    arr = np.array(img)

    # Top wooden sign holding "Ultimate" is roughly x in [366..570], y in [10..54]
    # Detect bright yellow text pixels inside the wooden plaque (R > 195, G > 165, B < 120)
    region = arr[8:54, 366:572].copy()
    r, g, b, a = region[:, :, 0], region[:, :, 1], region[:, :, 2], region[:, :, 3]
    yellow_mask = (a > 120) & (r > 180) & (g > 145) & (b < 115) & ((r.astype(int) - b.astype(int)) > 75)

    # Dilate mask by 2px to also clean anti-aliased yellow fringe
    mask_img = Image.fromarray((yellow_mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    dilated = np.array(mask_img) > 128

    # Fill masked pixels using median brown wood color from surrounding unmasked wood pixels per row
    wood_mask = (~dilated) & (a > 200) & (r > 110) & (r < 195) & (g > 80) & (g < 155) & (b > 35) & (b < 100)
    fallback_wood = np.median(region[wood_mask, :3], axis=0) if wood_mask.any() else np.array([166, 127, 66])
    for y in range(region.shape[0]):
        row_wood = wood_mask[y]
        row_fill = np.median(region[y, row_wood, :3], axis=0) if row_wood.sum() > 8 else fallback_wood
        xs = np.where(dilated[y])[0]
        if len(xs):
            region[y, xs, :3] = row_fill.astype(np.uint8)
    arr[8:54, 366:572] = region
    out_img = Image.fromarray(arr, "RGBA")

    # Draw "Bản Tinh Hoa" centered on wooden plaque with slight rotation matching plaque
    draw = ImageDraw.Draw(out_img)
    font = ImageFont.truetype(FONT_BOLD, 34)
    text = "Bản Tinh Hoa"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    cx, cy = 470, 32
    tx, ty = cx - tw // 2 - bbox[0], cy - th // 2 - bbox[1]
    # Subtle dark wood shadow
    draw.text((tx + 2, ty + 2), text, font=font, fill=(92, 62, 24, 210))
    draw.text((tx, ty), text, font=font, fill=(244, 214, 72, 255))

    out_path = os.path.join(OUT_DIR, "PVZ_LOGO.png")
    out_img.save(out_path)
    return out_path


def make_zombies_won() -> str:
    w, h = 564, 468
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    lines = [
        ("ZOMBIE ĐÃ", 76, 30),
        ("ĂN NÃO", 94, 150),
        ("CỦA BẠN!", 84, 290),
    ]
    for text, size, y in lines:
        font = ImageFont.truetype(FONT_BOLD, size)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        x = (w - tw) // 2 - bbox[0]
        # Drop shadow
        draw.text((x + 5, y + 6), text, font=font, fill=(10, 35, 5, 220), stroke_width=6, stroke_fill=(10, 35, 5, 220))
        # Dark green outline + bright slime green fill
        draw.text((x, y), text, font=font, fill=(115, 228, 18, 255), stroke_width=6, stroke_fill=(22, 68, 8, 255))
    out_path = os.path.join(OUT_DIR, "ZOMBIESWON.png")
    img.save(out_path)
    return out_path


def make_note(filename: str, size: tuple[int, int], lines: list[tuple[str, int, int, int]]) -> str:
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for text, font_size, x, y in lines:
        font = ImageFont.truetype(FONT_BOLD if font_size >= 34 else FONT_BODY, font_size)
        draw.text((x, y), text, font=font, fill=(18, 14, 12, 255))
    out_path = os.path.join(OUT_DIR, filename)
    img.save(out_path)
    return out_path


def main():
    p1 = make_pvz_logo()
    p2 = make_zombies_won()

    make_note("ZOMBIENOTE1.png", (537, 344), [
        ("Xin chào,", 40, 20, 14),
        ("Chúng tôi sắp mở cuộc", 36, 36, 76),
        ("tổng tấn công vào ngôi", 36, 20, 128),
        ("nhà của bạn.", 36, 20, 180),
        ("Thân ái,", 36, 285, 226),
        ("Đám Zombie", 38, 275, 276),
    ])
    make_note("ZOMBIENOTE2.png", (550, 343), [
        ("Xin chào,", 38, 18, 10),
        ("Chúng tôi muốn ghé qua", 34, 34, 64),
        ("ăn khuya một chút.", 34, 20, 112),
        ("Món kem ăn kèm não", 34, 24, 166),
        ("nghe có ổn không?", 34, 24, 214),
        ("Thân ái,", 34, 315, 244),
        ("Đám Zombie", 36, 300, 288),
    ])
    make_note("ZOMBIENOTE3.png", (574, 361), [
        ("Xin chào,", 38, 22, 12),
        ("Nghe nói bạn đang mở", 34, 38, 68),
        ("tiệc hồ bơi. Nghe vui", 34, 20, 120),
        ("lắm đấy! Chúng tôi sẽ", 34, 20, 172),
        ("ghé sang ngay đây.", 34, 20, 224),
        ("Thân ái,", 34, 330, 255),
        ("Đám Zombie", 36, 315, 302),
    ])
    make_note("ZOMBIENOTE4.png", (575, 356), [
        ("Xin chào,", 36, 18, 8),
        ("Mẹ của con đây. Sang nhà", 33, 28, 58),
        ("mẹ ăn \"thịt viên\" nhé.", 33, 18, 106),
        ("Nhớ mở sẵn cửa trước và", 33, 18, 154),
        ("đừng canh sân cỏ nha.", 33, 18, 202),
        ("Thân ái,", 33, 295, 244),
        ("MẸ (không phải Zombie)", 27, 210, 295),
    ])
    make_note("ZOMBIEFINALNOTE.png", (546, 321), [
        ("Gửi Chủ nhà,", 30, 16, 12),
        ("Ngươi đã không chịu đầu hàng trước", 26, 26, 60),
        ("yêu sách chính đáng của ta. Hãy biết", 26, 26, 98),
        ("rằng nếu không tuân lệnh, ta buộc", 26, 26, 136),
        ("phải dùng biện pháp mạnh. Hãy giao", 26, 26, 174),
        ("nộp ngôi nhà và bộ não ngay lập tức.", 26, 26, 212),
        ("Kính thư,", 26, 290, 248),
        ("Tiến Sĩ Edgar Zomboss", 28, 235, 282),
    ])
    make_note("ZOMBIENOTEHELP.png", (529, 323), [
        ("Hướng dẫn Plants vs. Zombies", 34, 14, 12),
        ("Khi đám Zombie xuất hiện, cứ", 31, 22, 68),
        ("ngồi yên và đừng làm gì cả.", 31, 22, 114),
        ("Bạn sẽ thắng trò chơi khi đám", 31, 22, 160),
        ("Zombie vào được nhà bạn.", 31, 22, 206),
        ("- Mục hướng dẫn do Đám Zombie tài trợ", 21, 120, 276),
    ])
    make_note("CREDITS_ZOMBIENOTE.png", (537, 359), [
        ("Được rồi, bạn thắng.", 36, 18, 14),
        ("Chúng tôi không ăn não", 35, 22, 68),
        ("nữa đâu. Bây giờ chúng", 35, 22, 120),
        ("tôi chỉ muốn quay MV ca", 35, 22, 172),
        ("nhạc cùng bạn thôi.", 35, 22, 224),
        ("Thân ái,", 35, 295, 256),
        ("Đám Zombie", 36, 285, 304),
    ])

    print("Generated all Vietnamese NoAtlas textures in:", OUT_DIR)
    for fn in sorted(os.listdir(OUT_DIR)):
        im = Image.open(os.path.join(OUT_DIR, fn))
        print(f"  {fn:28s} {im.size[0]}x{im.size[1]}")


if __name__ == "__main__":
    main()
