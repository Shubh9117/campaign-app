"""QR code generation for event feedback on-spot collection."""
import base64
import io
from typing import Optional


def generate_qr_base64(url: str, box_size: int = 10, border: int = 4) -> str:
    """Generate a PNG QR code and return as base64-encoded string."""
    try:
        import qrcode
        from qrcode.image.styledpil import StyledPilImage

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=box_size,
            border=border,
        )
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#1565c0", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except ImportError:
        # qrcode not installed — return placeholder
        return ""
    except Exception:
        return ""


def generate_qr_svg(url: str) -> str:
    """Generate an SVG QR code as a string."""
    try:
        import qrcode
        import qrcode.image.svg as svg

        factory = svg.SvgImage
        qr = qrcode.make(url, image_factory=factory)
        buffer = io.BytesIO()
        qr.save(buffer)
        return buffer.getvalue().decode("utf-8")
    except Exception:
        return ""
