"""
Pure-stdlib Open Sound Control (OSC 1.0) Encoder, Decoder, and SuperCollider Bridge.

Zero external dependencies. Speaks standard OSC 1.0 UDP packets directly to
SuperCollider (`sclang` on 127.0.0.1:57120 or `scsynth` on 127.0.0.1:57110),
with built-in capture mode for offline testing, dry-runs, and Studio telemetry.
"""

from __future__ import annotations

import socket
import struct
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple, Union

from .acoustics import Tone, resolve_tone
from .psyche import PsycheField
from .roots import PSYCHE_ROOTS

DEFAULT_OSC_HOST = "127.0.0.1"
DEFAULT_OSC_PORT = 57120  # sclang NetAddr.langPort


def _pad4(data: bytes) -> bytes:
    rem = len(data) % 4
    if rem == 0:
        return data
    return data + (b"\x00" * (4 - rem))


def encode_osc_string(text: str) -> bytes:
    raw = text.encode("utf-8") + b"\x00"
    return _pad4(raw)


def encode_osc_message(address: str, args: Iterable[Any] = ()) -> bytes:
    """Encode an OSC 1.0 packet (address, type-tag string, binary arguments)."""
    if not address.startswith("/"):
        address = "/" + address

    tags: List[str] = [","]
    payload = bytearray()

    for arg in args:
        if isinstance(arg, Tone):
            tags.append("f")
            payload.extend(struct.pack(">f", float(arg.hz)))
        elif isinstance(arg, bool):
            tags.append("T" if arg else "F")
        elif arg is None:
            tags.append("N")
        elif isinstance(arg, int):
            tags.append("i")
            payload.extend(struct.pack(">i", arg))
        elif isinstance(arg, float):
            tags.append("f")
            payload.extend(struct.pack(">f", arg))
        elif isinstance(arg, (bytes, bytearray)):
            tags.append("b")
            payload.extend(struct.pack(">i", len(arg)))
            payload.extend(_pad4(bytes(arg)))
        else:
            tags.append("s")
            payload.extend(encode_osc_string(str(arg)))

    return encode_osc_string(address) + encode_osc_string("".join(tags)) + bytes(payload)


def _read_osc_string(buf: bytes, offset: int) -> Tuple[str, int]:
    nul = buf.index(b"\x00", offset)
    text = buf[offset:nul].decode("utf-8")
    next_off = ((nul + 1) + 3) & ~3
    return text, next_off


def decode_osc_message(packet: bytes) -> Tuple[str, List[Any]]:
    """Decode an OSC 1.0 packet into (address, args)."""
    address, off = _read_osc_string(packet, 0)
    typetags, off = _read_osc_string(packet, off)
    if not typetags.startswith(","):
        raise ValueError(f"Invalid OSC type tag string: {typetags!r}")

    args: List[Any] = []
    for tag in typetags[1:]:
        if tag == "i":
            (val,) = struct.unpack_from(">i", packet, off)
            off += 4
            args.append(val)
        elif tag == "f":
            (val,) = struct.unpack_from(">f", packet, off)
            off += 4
            args.append(round(val, 6))
        elif tag == "s":
            val, off = _read_osc_string(packet, off)
            args.append(val)
        elif tag == "T":
            args.append(True)
        elif tag == "F":
            args.append(False)
        elif tag == "N":
            args.append(None)
        elif tag == "b":
            (blen,) = struct.unpack_from(">i", packet, off)
            off += 4
            args.append(packet[off : off + blen])
            off = ((off + blen) + 3) & ~3
        else:
            raise ValueError(f"Unsupported OSC type tag: {tag!r}")
    return address, args


@dataclass
class OscEvent:
    address: str
    args: List[Any]
    host: str
    port: int
    byte_length: int
    sent: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "address": self.address,
            "args": [a.hz if isinstance(a, Tone) else a for a in self.args],
            "host": self.host,
            "port": self.port,
            "bytes": self.byte_length,
            "sent": self.sent,
        }


@dataclass
class OscBridge:
    """UDP OSC dispatcher with graceful offline fallback and event ledger."""
    host: str = DEFAULT_OSC_HOST
    port: int = DEFAULT_OSC_PORT
    dry_run: bool = False
    events: List[OscEvent] = field(default_factory=list)

    def send(
        self,
        address: str,
        args: Iterable[Any] = (),
        host: Optional[str] = None,
        port: Optional[int] = None,
    ) -> Dict[str, Any]:
        target_host = host or self.host
        target_port = int(port if port is not None else self.port)
        arg_list = list(args)
        packet = encode_osc_message(address, arg_list)
        sent = False

        if not self.dry_run:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                    sock.sendto(packet, (target_host, target_port))
                    sent = True
            except OSError:
                # Sandboxed or unreachable UDP socket: still record packet cleanly
                sent = False

        ev = OscEvent(
            address=address if address.startswith("/") else "/" + address,
            args=arg_list,
            host=target_host,
            port=target_port,
            byte_length=len(packet),
            sent=sent,
        )
        self.events.append(ev)
        return ev.to_dict()

    def send_tone(
        self,
        spec: Union[Tone, int, float, str],
        amp: float = 0.22,
        dur: float = 1.8,
        pan: float = 0.0,
        hand: str = "silk",
        port: Optional[int] = None,
    ) -> Dict[str, Any]:
        t = resolve_tone(spec)
        return self.send(
            "/shaelunari/tone",
            [float(t.hz), float(amp), float(dur), float(pan), str(hand)],
            port=port,
        )

    def send_chord(
        self,
        tones: Iterable[Union[Tone, int, float, str]],
        amp: float = 0.18,
        dur: float = 2.6,
        hand: str = "silk",
        port: Optional[int] = None,
    ) -> Dict[str, Any]:
        resolved = [resolve_tone(x) for x in tones]
        freqs = [float(t.hz) for t in resolved]
        return self.send(
            "/shaelunari/chord",
            [float(amp), float(dur), str(hand), *freqs],
            port=port,
        )

    def send_weather(self, psyche: PsycheField, port: Optional[int] = None) -> Dict[str, Any]:
        vec = [float(psyche.get(r)) for r in PSYCHE_ROOTS]
        return self.send(
            "/shaelunari/weather",
            [*vec, psyche.resolved_lunar_phase(), psyche.dominant_root()],
            port=port,
        )

    def send_pause(self, dur: float = 1.2, port: Optional[int] = None) -> Dict[str, Any]:
        return self.send("/shaelunari/pause", [float(dur)], port=port)
