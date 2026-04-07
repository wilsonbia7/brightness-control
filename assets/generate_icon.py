"""Generate a professional app icon for Screen Brightness Control Tool."""
from PIL import Image, ImageDraw, ImageFont
import math
import os

def create_icon():
    size = 512
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background - rounded rectangle with gradient feel
    # Dark blue-gray base
    padding = 20
    radius = 80
    draw.rounded_rectangle(
        [padding, padding, size - padding, size - padding],
        radius=radius,
        fill=(30, 30, 46, 255),
    )

    # Inner glow ring
    center = size // 2
    outer_r = 170
    inner_r = 120

    # Draw sun rays
    num_rays = 12
    for i in range(num_rays):
        angle = (2 * math.pi * i) / num_rays
        ray_inner = inner_r + 30
        ray_outer = outer_r + 40

        x1 = center + ray_inner * math.cos(angle)
        y1 = center + ray_inner * math.sin(angle)
        x2 = center + ray_outer * math.cos(angle)
        y2 = center + ray_outer * math.sin(angle)

        # Thicker rays
        perp_angle = angle + math.pi / 2
        offset = 8
        px = offset * math.cos(perp_angle)
        py = offset * math.sin(perp_angle)

        draw.polygon(
            [
                (x1 + px, y1 + py),
                (x1 - px, y1 - py),
                (x2 - px, y2 - py),
                (x2 + px, y2 + py),
            ],
            fill=(255, 200, 50, 200),
        )

    # Outer circle glow
    for r in range(outer_r + 10, outer_r - 5, -1):
        alpha = int(80 * (1 - abs(r - outer_r) / 15))
        draw.ellipse(
            [center - r, center - r, center + r, center + r],
            outline=(255, 200, 50, max(0, alpha)),
            width=2,
        )

    # Main sun circle - golden gradient simulation
    for r in range(inner_r, 0, -1):
        ratio = r / inner_r
        red = int(255 * 0.95 + 255 * 0.05 * ratio)
        green = int(200 * ratio + 140 * (1 - ratio))
        blue = int(50 * ratio + 20 * (1 - ratio))
        draw.ellipse(
            [center - r, center - r, center + r, center + r],
            fill=(red, green, blue, 255),
        )

    # Brightness percentage text
    try:
        font = ImageFont.truetype("arial.ttf", 72)
    except OSError:
        font = ImageFont.load_default()

    # Draw a small brightness icon (half-circle) in the center
    half_r = 45
    draw.pieslice(
        [center - half_r, center - half_r, center + half_r, center + half_r],
        start=270,
        end=90,
        fill=(30, 30, 46, 220),
    )
    draw.pieslice(
        [center - half_r, center - half_r, center + half_r, center + half_r],
        start=90,
        end=270,
        fill=(255, 255, 240, 255),
    )

    # Save as multiple sizes
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Save PNG
    img.save(os.path.join(script_dir, "icon_512.png"), "PNG")

    # Create ICO with multiple sizes
    ico_sizes = [16, 24, 32, 48, 64, 128, 256]
    ico_images = []
    for s in ico_sizes:
        ico_images.append(img.resize((s, s), Image.LANCZOS))

    ico_images[0].save(
        os.path.join(script_dir, "icon.ico"),
        format="ICO",
        sizes=[(s, s) for s in ico_sizes],
        append_images=ico_images[1:],
    )

    print(f"Icons generated in {script_dir}")


if __name__ == "__main__":
    create_icon()
