# -*- coding: utf-8 -*-
"""生成应用图标 icon.png、icon.ico（Windows）、icon.icns（macOS）"""
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("生成图标需要 Pillow，请先安装依赖：")
    print("  pip install -r requirements.txt")
    print("或：pip install Pillow")
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parent
SIZE = 256
PAD = 24


def main():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 圆角矩形背景（蓝青色）
    margin = 8
    draw.rounded_rectangle(
        [margin, margin, SIZE - margin, SIZE - margin],
        radius=48,
        fill="#0288D1",
        outline="#01579B",
        width=2,
    )

    # 两个“设备”矩形（代表 PC / 手机）
    box_h = 56
    box_w = 40
    left = PAD + 20
    right = SIZE - PAD - 20 - box_w
    mid_y = (SIZE - box_h) // 2

    # 左设备
    draw.rounded_rectangle(
        [left, mid_y, left + box_w, mid_y + box_h],
        radius=8,
        fill="#E3F2FD",
        outline="#BBDEFB",
        width=2,
    )
    # 右设备
    draw.rounded_rectangle(
        [right, mid_y, right + box_w, mid_y + box_h],
        radius=8,
        fill="#E3F2FD",
        outline="#BBDEFB",
        width=2,
    )

    # 中间双向箭头（传输）
    cx = SIZE // 2
    arrow_y = mid_y + box_h // 2
    gap = 28
    # 左箭头
    draw.polygon(
        [
            (cx - gap - 20, arrow_y),
            (cx - gap, arrow_y - 14),
            (cx - gap, arrow_y - 6),
            (cx - gap - 8, arrow_y - 6),
            (cx - gap - 8, arrow_y + 6),
            (cx - gap, arrow_y + 6),
            (cx - gap, arrow_y + 14),
        ],
        fill="#FFFFFF",
    )
    # 右箭头
    draw.polygon(
        [
            (cx + gap + 20, arrow_y),
            (cx + gap, arrow_y + 14),
            (cx + gap, arrow_y + 6),
            (cx + gap + 8, arrow_y + 6),
            (cx + gap + 8, arrow_y - 6),
            (cx + gap, arrow_y - 6),
            (cx + gap, arrow_y - 14),
        ],
        fill="#FFFFFF",
    )
    # 中间连接线
    draw.rounded_rectangle(
        [cx - gap - 4, arrow_y - 4, cx + gap + 4, arrow_y + 4],
        radius=4,
        fill="#B3E5FC",
    )

    out = BASE_DIR / "icon.png"
    img.save(out, "PNG")
    print(f"已生成: {out}")

    # Windows 打包用 .ico（多尺寸）
    out_ico = BASE_DIR / "icon.ico"
    sizes = [(256, 256), (48, 48), (32, 32), (16, 16)]
    img_ico = img.resize((256, 256), Image.Resampling.LANCZOS)
    img_ico.save(out_ico, format="ICO", sizes=sizes)
    print(f"已生成: {out_ico}")

    # macOS 打包用 .icns（仅 macOS 上可生成，需 iconutil）
    if sys.platform == "darwin":
        iconset = BASE_DIR / "icon.iconset"
        iconset.mkdir(exist_ok=True)
        for w, name in [
            (16, "icon_16x16.png"),
            (32, "icon_16x16@2x.png"),
            (32, "icon_32x32.png"),
            (64, "icon_32x32@2x.png"),
            (128, "icon_128x128.png"),
            (256, "icon_128x128@2x.png"),
            (256, "icon_256x256.png"),
            (512, "icon_256x256@2x.png"),
            (512, "icon_512x512.png"),
            (1024, "icon_512x512@2x.png"),
        ]:
            small = img.resize((w, w), Image.Resampling.LANCZOS)
            small.save(iconset / name, "PNG")
        out_icns = BASE_DIR / "icon.icns"
        subprocess.run(
            ["iconutil", "-c", "icns", str(iconset), "-o", str(out_icns)],
            check=True,
        )
        print(f"已生成: {out_icns}")
        for f in iconset.iterdir():
            f.unlink()
        iconset.rmdir()
    else:
        print("(非 macOS，跳过 icon.icns；在 Mac 上运行可生成 .icns)")


if __name__ == "__main__":
    main()
