"""Build five synthetic laboratory frames, without starting RF or transmitting.

Native transmission is an explicit espctrl.esp_wifi_80211_tx() call; see docs.
"""
import apphw
import wifi_frames


def main():
    source = b"\x02\x00\x00\x00\x00\x01"
    peer = b"\x02\x00\x00\x00\x00\x02"
    vectors = (
        ("Beacon", wifi_frames.beacon(source, ssid=b"PWKS2-Lab", channel=1)),
        ("Probe request", wifi_frames.probe_request(source, ssid=b"PWKS2-Lab")),
        ("Probe response", wifi_frames.probe_response(source, peer, ssid=b"PWKS2-Lab")),
        ("Action", wifi_frames.action(source, peer, source, 127, b"\x02\x00\x00\x01Lab")),
        ("Non-QoS Data", wifi_frames.data(peer, source, source, b"\xaa\xaa\x03\0\0\0\x88\xb5Lab")),
    )
    rows = []
    for name, frame in vectors:
        row = "%s: %d bytes" % (name, len(frame))
        print(row, bytes(frame))
        rows.append(row)
    apphw.hw_result_set("802.11 frames", rows)


main()
