"""Offline QR code generator for Drezz Local Server-Chat."""

import io

import segno


def make_qr_svg(data):
    if not isinstance(data, str) or not data.strip():
        raise ValueError("QR data tidak valid.")

    qr = segno.make(
        data.strip(),
        error="M",
        micro=False
    )

    output = io.BytesIO()

    qr.save(
        output,
        kind="svg",
        scale=6,
        border=2,
        dark="#00E5FF",
        light="#101820"
    )

    return output.getvalue()
