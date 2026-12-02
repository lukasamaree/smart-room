"""Lighting targets from LEE Filters' Daylight (Source C) measurements.

Rows are (x, y, transmission Y percent). Source pages are listed in README.
The bulb approximation assumes linear RGB drives and sRGB primaries.
"""

LEE_XYY = {
    "brown": (0.498, 0.437, 1.5),
    "chocolate": (0.380, 0.363, 26.4),
    "lightred": (0.670, 0.313, 11.0),
    "halfmustardyellow": (0.500, 0.496, 13.7),
}


def named_target(key, css_hex):
    if key in LEE_XYY:
        x, y, transmission = LEE_XYY[key]
        Y = transmission / 100
        X, Z = x * Y / y, (1 - x - y) * Y / y
        channels = (3.2406*X - 1.5372*Y - 0.4986*Z,
                    -0.9689*X + 1.8758*Y + 0.0415*Z,
                    0.0557*X - 0.2040*Y + 1.0570*Z)
    else:
        values = (v / 255 for v in bytes.fromhex(css_hex))
        channels = tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055)**2.4
                         for v in values)
    peak = max(channels)
    percent = max(1, min(100, round(peak * 100)))
    rgb = tuple(round(255 * min(1, max(0, c) / (percent / 100))) for c in channels)
    return rgb, percent
