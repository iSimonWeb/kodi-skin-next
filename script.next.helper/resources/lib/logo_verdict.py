# SPDX-License-Identifier: GPL-2.0-only
"""A logo's verdict, as colours.logo_verdict measures it and logos.py caches
it. No Kodi or PIL imports, so the service reads it without loading either."""
LIGHT = "light"        # white or grey: light mode inks it
MIXED = "mixed"        # white beside colour: light mode draws a shadow behind it
COLOURED = "coloured"  # shown as it is
