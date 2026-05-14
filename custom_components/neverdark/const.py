"""Constants for the Neverdark integration."""

import logging
from datetime import timedelta

DOMAIN = "neverdark"

LOGGER = logging.getLogger(__package__)

SCAN_INTERVAL = timedelta(seconds=5)
