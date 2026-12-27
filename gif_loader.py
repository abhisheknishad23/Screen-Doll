"""Pillow transparent animated GIF loader."""

import os
from PIL import Image, ImageTk, ImageSequence, ImageOps


def load_gif_frames(path, size=(230, 230), chroma_rgb=(255, 0, 255), flip=False):
    if not os.path.exists(path):
        raise FileNotFoundError(f"GIF file nahi mili: {path}")

    gif = Image.open(path)
    frames = []
    durations = []

    for raw_frame in ImageSequence.Iterator(gif):
        frame = raw_frame.convert("RGBA")
        if flip:
            frame = ImageOps.mirror(frame)

        frame.thumbnail(size, Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
        canvas.paste(frame, ((size[0] - frame.width) // 2, size[1] - frame.height), frame)

        alpha = canvas.split()[3].point(lambda a: 255 if a > 128 else 0)
        bg = Image.new("RGB", size, chroma_rgb)
        bg.paste(canvas.convert("RGB"), (0, 0), mask=alpha)

        frames.append(ImageTk.PhotoImage(bg))
        durations.append(max(40, int(raw_frame.info.get("duration", 100))))

    return frames, durations
