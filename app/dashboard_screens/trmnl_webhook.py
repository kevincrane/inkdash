import logging

import requests

from app.config import TRMNL_WEBHOOK_URL, TRMNL_WEBHOOK_ENABLED


def post_image_to_trmnl(image_path: str) -> None:
    """ POST a rendered image to the TRMNL webhook so it can be shown on a TRMNL e-ink display.

        Sends the raw image bytes as the request body per the webhook contract:
        https://help.trmnl.com/en/articles/13213669-webhook-image
    """
    if not TRMNL_WEBHOOK_ENABLED:
        logging.info('TRMNL webhook disabled; skipping image post')
        return

    if not TRMNL_WEBHOOK_URL:
        logging.warning('TRMNL webhook enabled but TRMNL_WEBHOOK_URL is unset; skipping')
        return

    with open(image_path, 'rb') as image_file:
        response = requests.post(
            TRMNL_WEBHOOK_URL,
            data=image_file.read(),
            headers={'Content-Type': 'image/bmp'},
            timeout=30,
        )
    response.raise_for_status()
    logging.info('Posted page1 image to TRMNL webhook (HTTP %s)', response.status_code)
