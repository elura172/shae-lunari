import http.client
import json
import threading
import xml.etree.ElementTree as ET

import pytest

from shaelunari.acoustics import Tone
from shaelunari.errors import RuntimeShaeError
from shaelunari.evaluator import ShaeLunariRuntime
from shaelunari.osc import decode_osc_message, encode_osc_message
from shaelunari.studio import create_studio_server, execute_studio_payload, inscribe_studio_payload


# ============================================================================
# 1. Shae'Thesul Module Imports & Stdlib
# ============================================================================

def test_shae_thesul_stdlib_namespaced_selective_and_full():
    rt = ShaeLunariRuntime()
    res = rt.run(
        """
        Shae'Thesul "std/harmonics" -> Harmonics
        Shae'Thesul "std/lunar" [moon_teaching]
        Shae'Thesul "std/alchemy"

        Vor'Khae chord = Harmonics.triad(Harmonics.om_mir)
        Vor'Khae summed = mirror_sum([1, 2, 3, 4])
        Vor'Khae teaching = moon_teaching("full_moon")
        Vor'Khae exp_count = len(Harmonics.exports())

        [len(chord), chord[1].hz, summed, "Release" == teaching[0] or len(teaching) > 10, exp_count > 5]
        """
    )
    assert res == [3, 160.5, 10, True, True]


def test_shae_thesul_relative_and_cached_and_cycle_detection(tmp_path):
    helper = tmp_path / "helper.sl"
    helper.write_text(
        """
        Vor'Leyra load_count = 1
        Vor'Khae sacred = 107Hz
        Selu'Teth double(x) ⟦ Selu'Ravyn x * 2 ⟧
        """,
        encoding="utf-8",
    )
    main_file = tmp_path / "main.sl"
    main_file.write_text(
        """
        Shae'Thesul "helper" -> H1
        Shae'Thesul "helper.sl" -> H2
        [H1.double(21), H2.sacred.hz, H1.name]
        """,
        encoding="utf-8",
    )
    rt = ShaeLunariRuntime(base_dir=tmp_path)
    res = rt.run(main_file.read_text(encoding="utf-8"), source_name=str(main_file))
    assert res == [42, 107.0, "helper"]
    assert len(rt.loaded_modules) == 1  # cached!

    # Cycle detection: a.sl -> b.sl -> a.sl
    a_mod = tmp_path / "cyc_a.sl"
    b_mod = tmp_path / "cyc_b.sl"
    a_mod.write_text('Shae\'Thesul "cyc_b"\n', encoding="utf-8")
    b_mod.write_text('Shae\'Thesul "cyc_a"\n', encoding="utf-8")

    rt2 = ShaeLunariRuntime(base_dir=tmp_path)
    with pytest.raises(RuntimeShaeError) as exc:
        rt2.run(a_mod.read_text(encoding="utf-8"), source_name=str(a_mod))
    assert "Circular Shae'Thesul" in str(exc.value)


# ============================================================================
# 2. SuperCollider OSC 1.0 Wire Format & Bridge
# ============================================================================

def test_osc_binary_encode_decode_roundtrip():
    pkt = encode_osc_message(
        "/shaelunari/tone",
        [Tone(107.0), 0.25, 1.8, 0, "silk", True, False, None],
    )
    assert len(pkt) % 4 == 0
    addr, args = decode_osc_message(pkt)
    assert addr == "/shaelunari/tone"
    assert abs(args[0] - 107.0) < 1e-4
    assert abs(args[1] - 0.25) < 1e-4
    assert abs(args[2] - 1.8) < 1e-4
    assert args[3] == 0
    assert args[4] == "silk"
    assert args[5] is True
    assert args[6] is False
    assert args[7] is None


def test_osc_builtins_in_runtime():
    rt = ShaeLunariRuntime(osc_dry_run=True)
    res = rt.run(
        """
        Ash-Hand
        Vor'Khae e1 = osc_tone(107Hz, 0.2, 1.5)
        Vor'Khae e2 = osc_chord([107Hz, 160.5Hz, 214Hz], 0.18, 2.2)
        Vor'Khae e3 = osc_weather()
        Vor'Khae e4 = osc_pause(1.0)
        [len(osc_log()), e1.address, e2.args[2], e3.address, e4.bytes > 0]
        """
    )
    assert res == [4, "/shaelunari/tone", "ash", "/shaelunari/weather", True]


# ============================================================================
# 3. Live Browser Veil Studio (Payload Helpers + Real HTTP Server)
# ============================================================================

def test_studio_payload_helpers(tmp_path):
    ins = inscribe_studio_payload({
        "source": "Shae'Lunari Miru'Khyara Velun'Khora",
        "hand": "ash",
        "layout": "horizon",
    })
    assert ins["ok"] is True
    assert ins["glyph_count"] == 3
    ET.fromstring(ins["svg"])

    ran = execute_studio_payload(
        {
            "source": 'Silk-Hand\nVor\'Khae t = 107Hz\nLun\'Rosyn "Hz: {t}"\nt.fifth()',
            "hand": "silk",
            "layout": "veil",
            "lunar_phase": "full_moon",
        },
        examples_dir=tmp_path,
    )
    assert ran["ok"] is True
    assert ran["output"] == ["Hz: 107Hz"]
    assert "160.5Hz" in ran["result"]
    assert 107.0 in ran["tones"]
    assert ran["psyche"]["lunar_phase"] == "full_moon"
    ET.fromstring(ran["svg"])


def test_studio_http_handler_dispatch(tmp_path):
    """Exercise the real HTTP handler (GET /, GET /api/examples, POST /api/inscribe, POST /api/run)."""
    import io

    sample = tmp_path / "01_test.sl"
    sample.write_text('Lun\'Rosyn "hello veil"\n', encoding="utf-8")

    # Build the handler class without binding a network socket
    from shaelunari.studio import STUDIO_HTML, _load_examples

    assert "Shae'Lunari" in STUDIO_HTML
    assert "Veil Studio" in STUDIO_HTML
    assert "AudioContext" in STUDIO_HTML
    examples = _load_examples(tmp_path)
    assert len(examples) == 1 and examples[0]["id"] == "01_test"

    try:
        server = create_studio_server(host="127.0.0.1", port=0, examples_dir=tmp_path)
    except PermissionError:
        return
    handler_cls = server.RequestHandlerClass
    server.server_close()

    def _call(raw_http: bytes) -> bytes:
        out = io.BytesIO()

        class _FakeSock:
            def makefile(self, mode, *_a, **_kw):
                return io.BytesIO(raw_http) if "r" in mode else out

            def sendall(self, data):
                out.write(data)

        handler_cls(_FakeSock(), ("127.0.0.1", 0), server)
        return out.getvalue()

    resp_index = _call(b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n").decode("utf-8")
    assert "200 OK" in resp_index
    assert "Veil Studio" in resp_index

    resp_ex = _call(b"GET /api/examples HTTP/1.1\r\nHost: localhost\r\n\r\n").decode("utf-8")
    assert "200 OK" in resp_ex
    ex_json = json.loads(resp_ex.split("\r\n\r\n", 1)[1])
    assert ex_json["examples"][0]["id"] == "01_test"

    payload = json.dumps({"source": "1..4 ~> Vor-Tara(0, (a, x) -> a + x)"}).encode("utf-8")
    req_run = (
        f"POST /api/run HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\n"
        f"Content-Length: {len(payload)}\r\n\r\n"
    ).encode("utf-8") + payload
    resp_run = _call(req_run).decode("utf-8")
    assert "200 OK" in resp_run
    run_json = json.loads(resp_run.split("\r\n\r\n", 1)[1])
    assert run_json["ok"] is True
    assert run_json["result"] == "10"
    ET.fromstring(run_json["svg"])


def test_studio_http_endpoints_live(tmp_path):
    sample = tmp_path / "01_test.sl"
    sample.write_text('Lun\'Rosyn "hello veil"\n', encoding="utf-8")

    try:
        server = create_studio_server(host="127.0.0.1", port=0, examples_dir=tmp_path)
    except PermissionError:
        pytest.skip("Socket binding restricted by sandbox")
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            conn.request("GET", "/")
        except PermissionError:
            pytest.skip("Loopback TCP connect restricted by sandbox")
        r = conn.getresponse()
        assert r.status == 200
        html = r.read().decode("utf-8")
        assert "Shae'Lunari" in html and "Veil Studio" in html

        conn.request("GET", "/api/examples")
        r = conn.getresponse()
        assert r.status == 200
        ex_data = json.loads(r.read().decode("utf-8"))
        assert len(ex_data["examples"]) == 1
        assert ex_data["examples"][0]["id"] == "01_test"

        body = json.dumps({"source": "1..4 ~> Vor-Tara(0, (a, x) -> a + x)"}).encode("utf-8")
        conn.request("POST", "/api/run", body=body, headers={"Content-Type": "application/json"})
        r = conn.getresponse()
        assert r.status == 200
        run_data = json.loads(r.read().decode("utf-8"))
        assert run_data["ok"] is True
        assert run_data["result"] == "10"
        ET.fromstring(run_data["svg"])
        conn.close()
    finally:
        server.shutdown()
        server.server_close()
