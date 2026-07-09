import io
import base64
from PIL import Image, ImageDraw


QUIET_ZONE = 4       
MODULE_SIZE = 12



def render_to_bytes(matrix: list, module_size: int = MODULE_SIZE) -> bytes:

    size = len(matrix)
    canvas = (size + 2 * QUIET_ZONE) * module_size

    img = Image.new('RGB', (canvas, canvas), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    for r in range(size):
        for c in range(size):
            if matrix[r][c] == 1:
                x0 = (c + QUIET_ZONE) * module_size
                y0 = (r + QUIET_ZONE) * module_size
                x1 = x0 + module_size
                y1 = y0 + module_size
                draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(0, 0, 0))

    buf = io.BytesIO()
    img.save(buf, format='PNG', optimize=True)
    return buf.getvalue()


def render_to_base64(matrix: list, module_size: int = MODULE_SIZE) -> str:
    return base64.b64encode(render_to_bytes(matrix, module_size)).decode('ascii')
