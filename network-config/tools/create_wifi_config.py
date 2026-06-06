#!/usr/bin/env python3
"""Create a macOS Wi-Fi configuration profile and matching Wi-Fi QR payload.

The .mobileconfig file is the best match for macOS because it uses Apple's
configuration-profile format. The QR payload follows the common Wi-Fi QR
standard used by camera apps and phones.
"""

from __future__ import annotations

import argparse
import importlib.util
import plistlib
import re
import sys
import uuid
from pathlib import Path
from typing import Any

QR_AVAILABLE = importlib.util.find_spec("qrcode") is not None
if QR_AVAILABLE:
    import qrcode
    import qrcode.image.svg


def _slug(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip()).strip("-")
    return slug or "wifi"


def _escape_wifi_qr(value: str) -> str:
    """Escape special characters for the de-facto WIFI: QR payload format."""
    return (
        value.replace("\\", "\\\\")
        .replace(";", r"\;")
        .replace(",", r"\,")
        .replace(":", r"\:")
        .replace('"', r"\"")
    )


def _security_for_qr(security: str) -> str:
    if security == "none":
        return "nopass"
    if security == "wep":
        return "WEP"
    return "WPA"


def _encryption_for_mobileconfig(security: str) -> str:
    if security == "none":
        return "None"
    if security == "wep":
        return "WEP"
    if security == "any":
        return "Any"
    return "WPA"


def build_wifi_qr_payload(ssid: str, password: str, security: str, hidden: bool) -> str:
    fields = [
        f"T:{_security_for_qr(security)}",
        f"S:{_escape_wifi_qr(ssid)}",
    ]
    if security != "none":
        fields.append(f"P:{_escape_wifi_qr(password)}")
    if hidden:
        fields.append("H:true")
    return "WIFI:" + ";".join(fields) + ";;"


def build_mobileconfig(args: argparse.Namespace) -> dict[str, Any]:
    profile_seed = f"{args.identifier_prefix}.{args.ssid}"
    payload_seed = f"{profile_seed}.wifi"
    payload_content: dict[str, Any] = {
        "AutoJoin": args.auto_join,
        "EncryptionType": _encryption_for_mobileconfig(args.security),
        "HIDDEN_NETWORK": args.hidden,
        "PayloadDescription": f"Configures the {args.ssid} Wi-Fi network.",
        "PayloadDisplayName": f"Wi-Fi: {args.ssid}",
        "PayloadIdentifier": f"{args.identifier_prefix}.wifi.{_slug(args.ssid)}",
        "PayloadType": "com.apple.wifi.managed",
        "PayloadUUID": str(uuid.uuid5(uuid.NAMESPACE_DNS, payload_seed)).upper(),
        "PayloadVersion": 1,
        "ProxyType": "None",
        "SSID_STR": args.ssid,
    }
    if args.security != "none":
        payload_content["Password"] = args.password

    return {
        "PayloadContent": [payload_content],
        "PayloadDescription": f"Adds the {args.ssid} Wi-Fi network on macOS.",
        "PayloadDisplayName": args.display_name or f"Wi-Fi: {args.ssid}",
        "PayloadIdentifier": f"{args.identifier_prefix}.profile.{_slug(args.ssid)}",
        "PayloadOrganization": args.organization,
        "PayloadRemovalDisallowed": False,
        "PayloadScope": "System",
        "PayloadType": "Configuration",
        "PayloadUUID": str(uuid.uuid5(uuid.NAMESPACE_DNS, profile_seed)).upper(),
        "PayloadVersion": 1,
    }


def write_qr_svg(payload: str, path: Path) -> None:
    if not QR_AVAILABLE:
        return
    factory = qrcode.image.svg.SvgPathImage
    image = qrcode.make(payload, image_factory=factory, border=4)
    image.save(path)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ssid", required=True, help="Wi-Fi network name exactly as broadcast")
    parser.add_argument("--password", default="", help="Wi-Fi password; omit only with --security none")
    parser.add_argument(
        "--security",
        choices=("wpa", "wep", "none", "any"),
        default="wpa",
        help="Network security. macOS profile WPA covers WPA/WPA2/WPA3 personal networks.",
    )
    parser.add_argument("--hidden", action="store_true", help="Mark this as a hidden SSID")
    parser.add_argument("--no-auto-join", dest="auto_join", action="store_false", help="Disable AutoJoin")
    parser.add_argument("--organization", default="Aidan Smith", help="PayloadOrganization value")
    parser.add_argument("--identifier-prefix", default="com.aidan420nan.network", help="Reverse-DNS payload identifier prefix")
    parser.add_argument("--display-name", default="", help="Profile display name")
    parser.add_argument("--output-dir", default="network-config/generated", help="Directory for generated files")
    args = parser.parse_args(argv)
    if args.security != "none" and not args.password:
        parser.error("--password is required unless --security none is used")
    return args


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    slug = _slug(args.ssid)
    profile_path = output_dir / f"{slug}.mobileconfig"
    payload_path = output_dir / f"{slug}-wifi-qr.txt"
    svg_path = output_dir / f"{slug}-wifi-qr.svg"

    profile = build_mobileconfig(args)
    with profile_path.open("wb") as profile_file:
        plistlib.dump(profile, profile_file, sort_keys=False)

    qr_payload = build_wifi_qr_payload(args.ssid, args.password, args.security, args.hidden)
    payload_path.write_text(qr_payload + "\n", encoding="utf-8")
    print(f"Wrote macOS profile: {profile_path}")
    print(f"Wrote Wi-Fi QR payload: {payload_path}")
    if QR_AVAILABLE:
        write_qr_svg(qr_payload, svg_path)
        print(f"Wrote QR SVG: {svg_path}")
    else:
        print("Note: install network-config/requirements.txt and rerun to render a QR SVG.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
