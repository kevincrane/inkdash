import io

import requests
from flask import current_app
from PIL import Image

from app.config import TRMNL_WEBHOOK_URL, TRMNL_WEBHOOK_ENABLED


def post_image_to_trmnl(image_path: str) -> None:
    """ POST a rendered image to the TRMNL webhook so it can be shown on a TRMNL e-ink display.

        The image is sent as a compressed PNG: TRMNL devices cap uploads at 750 KB, which the
        uncompressed BMP exceeds, while a grayscale PNG of the same dashboard is an order of
        magnitude smaller. Webhook contract:
        https://help.trmnl.com/en/articles/13213669-webhook-image
    """
    if not TRMNL_WEBHOOK_ENABLED:
        current_app.logger.info('TRMNL webhook disabled; skipping image post')
        return

    if not TRMNL_WEBHOOK_URL:
        current_app.logger.warning('TRMNL webhook enabled but TRMNL_WEBHOOK_URL is unset; skipping')
        return

    png_buffer = io.BytesIO()
    with Image.open(image_path) as image:
        image.save(png_buffer, format='PNG', optimize=True)
    png_bytes = png_buffer.getvalue()

    response = requests.post(
        TRMNL_WEBHOOK_URL,
        data=png_bytes,
        headers={'Content-Type': 'image/png'},
        timeout=30,
    )
    response.raise_for_status()
    current_app.logger.info('Posted page1 image to TRMNL webhook (%d KB, HTTP %s)',
                            len(png_bytes) // 1024, response.status_code)
