import io
import base64
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H

EC_MAP = {
    'L': ERROR_CORRECT_L,
    'M': ERROR_CORRECT_M,
    'Q': ERROR_CORRECT_Q,
    'H': ERROR_CORRECT_H,
}

EC_LABELS = {'L': 'L', 'M': 'M', 'Q': 'Q', 'H': 'H'}


def generate_qr(text: str, ec_level: str = 'M') -> dict:
    
    ec_level = ec_level.strip().upper()
    if ec_level not in EC_MAP:
        raise ValueError(f"Invalid EC level '{ec_level}'. Use L, M, Q, or H.")

    if not text:
        raise ValueError("Text cannot be empty.")

    qr = qrcode.QRCode(
        error_correction=EC_MAP[ec_level],
        box_size=12,
        border=4,
    )
    qr.add_data(text)
    qr.make(fit=True)

    img = qr.make_image(fill_color='black', back_color='white')

    buf = io.BytesIO()
    img.save(buf, 'PNG')
    img_b64 = base64.b64encode(buf.getvalue()).decode('ascii')

    return {
        'image_b64': img_b64,
        'ec_level':  ec_level,
    }
