"""Exit 0 if the gamepad icon is beside the battery reading in a 640x480 picture of the menu."""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB').resize((640, 480))
# Where the icon sits at the Default font size, starting just past a 100% battery reading. The panels behind it are dimmed.
box = im.crop((179, 10, 205, 40))
n = sum(min(box.getpixel((x, y))) > 140 for x in range(box.width) for y in range(box.height))
print(f'Icon area: {n} bright pixels'); sys.exit(0 if n >= 60 else 1)
