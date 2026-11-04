"""Offline 802.11 frame builders, without FCS or radiotap; no radio operations.

The ESP-IDF raw TX driver remains responsible for supported frame types/flags.
Addresses are raw six-byte MAC values; all builders return fresh bytearrays.
"""
import struct

API_VERSION = 1
MAX_FRAME = 1500
BROADCAST = b"\xff\xff\xff\xff\xff\xff"
DEFAULT_RATES = b"\x82\x84\x8b\x96"  # 1/2/5.5/11 Mbps, basic


def _uint(value, bits, name):
    if type(value) is not int:
        raise TypeError(name + " must be int")
    if not 0 <= value < (1 << bits):
        raise ValueError(name + " out of range")
    return value


def _binary(value, maximum, name):
    if not isinstance(value, (bytes, bytearray, memoryview)):
        raise TypeError(name + " must be bytes-like")
    if len(value) > maximum:
        raise ValueError(name + " too long")
    value = bytes(value)
    if len(value) > maximum:
        raise ValueError(name + " too long")
    return value


def _mac(value):
    value = _binary(value, 6, "MAC")
    if len(value) != 6:
        raise ValueError("MAC must contain 6 bytes")
    return value


def _ssid(value):
    if isinstance(value, str):
        if len(value) > 32:
            raise ValueError("SSID exceeds 32 bytes")
        value = value.encode("utf-8")
    return _binary(value, 32, "SSID")


def ie(element_id, value):
    """Encode one information element; value is at most 255 bytes."""
    element_id = _uint(element_id, 8, "element_id")
    value = _binary(value, 255, "IE")
    return bytes((element_id, len(value))) + value


def _header(control, addr1, addr2, addr3, seq, duration, fragment=0, addr4=None):
    header = bytearray(struct.pack("<HH", control, _uint(duration, 16, "duration")))
    header.extend(_mac(addr1))
    header.extend(_mac(addr2))
    header.extend(_mac(addr3))
    header.extend(struct.pack("<H", (_uint(seq, 12, "seq") << 4) | _uint(fragment, 4, "fragment")))
    if addr4 is not None:
        header.extend(_mac(addr4))
    return header


def _frame(header, body):
    if len(header) + len(body) > MAX_FRAME:
        raise ValueError("Frame exceeds 1500 bytes")
    header.extend(body)
    return header


def _discovery_ies(ssid, rates, channel, extra):
    rates = _binary(rates, 8, "rates")
    if not rates:
        raise ValueError("rates must contain 1..8 encoded rates")
    result = ie(0, _ssid(ssid)) + ie(1, rates)
    if channel is not None:
        if type(channel) is not int or not 1 <= channel <= 14:
            raise ValueError("channel must be 1..14")
        result += ie(3, bytes((channel,)))
    return result + _binary(extra, MAX_FRAME - 24, "ies")


def beacon(source, *, bssid=None, ssid=b"PWKS2-Lab", channel=1, interval=100,
           capability=1, timestamp=0, seq=0, duration=0, rates=DEFAULT_RATES, ies=b""):
    """Beacon: broadcast destination, fixed timestamp/interval/capability + IEs."""
    source = _mac(source)
    header = _header(0x0080, BROADCAST, source, source if bssid is None else bssid, seq, duration)
    fixed = struct.pack("<QHH", _uint(timestamp, 64, "timestamp"),
                        _uint(interval, 16, "interval"), _uint(capability, 16, "capability"))
    return _frame(header, fixed + _discovery_ies(ssid, rates, channel, ies))


def probe_request(source, *, ssid=b"", destination=BROADCAST, bssid=BROADCAST,
                  seq=0, duration=0, rates=DEFAULT_RATES, ies=b""):
    """Wildcard or directed Probe Request; no automatic response/capture."""
    return _frame(_header(0x0040, destination, source, bssid, seq, duration),
                  _discovery_ies(ssid, rates, None, ies))


def probe_response(source, destination, *, bssid=None, ssid=b"PWKS2-Lab", channel=1,
                   interval=100, capability=1, timestamp=0, seq=0, duration=0,
                   rates=DEFAULT_RATES, ies=b""):
    """Probe Response; destination must be supplied explicitly."""
    source = _mac(source)
    header = _header(0x0050, destination, source, source if bssid is None else bssid, seq, duration)
    fixed = struct.pack("<QHH", _uint(timestamp, 64, "timestamp"),
                        _uint(interval, 16, "interval"), _uint(capability, 16, "capability"))
    return _frame(header, fixed + _discovery_ies(ssid, rates, channel, ies))


def action(source, destination, bssid, category, payload=b"", *, seq=0, duration=0):
    """Action category + caller-defined body (including action code/OUI as needed)."""
    body = bytes((_uint(category, 8, "category"),)) + _binary(payload, MAX_FRAME - 25, "payload")
    return _frame(_header(0x00d0, destination, source, bssid, seq, duration), body)


def data(addr1, addr2, addr3, payload=b"", *, to_ds=False, from_ds=False,
         addr4=None, seq=0, fragment=0, duration=0):
    """Non-QoS Data; raw MSDU bytes, no implicit LLC/SNAP or encryption.

    to_ds/from_ds select address interpretation. Both true require addr4;
    frame generation does not guarantee the SDK driver accepts that DS mode.
    """
    if type(to_ds) is not bool or type(from_ds) is not bool:
        raise TypeError("DS flags must be bool")
    four = to_ds and from_ds
    if four != (addr4 is not None):
        raise ValueError("addr4 is required only when both DS flags are true")
    control = 0x0008 | (0x0100 if to_ds else 0) | (0x0200 if from_ds else 0)
    header = _header(control, addr1, addr2, addr3, seq, duration, fragment, addr4)
    return _frame(header, _binary(payload, MAX_FRAME - len(header), "payload"))
