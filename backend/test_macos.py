"""On a Mac, Piper auto-installs the release's macOS tarball for this chip."""

import io
import platform
import sys
import tarfile

import backend as piper


def _tarball() -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        info = tarfile.TarInfo("piper/piper")
        info.size, info.mode = 3, 0o755
        tf.addfile(info, io.BytesIO(b"bin"))
    return buf.getvalue()


def test_mac_engine_url_per_chip(monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(platform, "machine", lambda: "arm64")
    assert piper._engine_url().endswith("/piper_macos_aarch64.tar.gz")
    monkeypatch.setattr(platform, "machine", lambda: "x86_64")
    assert piper._engine_url().endswith("/piper_macos_x64.tar.gz")
    monkeypatch.setattr(sys, "platform", "linux")
    assert piper._engine_url() is None


def test_mac_unpacks_the_tarball_into_bin(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(piper, "bin_dir", lambda: tmp_path / "bin")
    monkeypatch.setattr(piper, "_download", lambda url: _tarball())
    exe = piper._ensure_piper()
    assert exe and exe.endswith("piper") and open(exe, "rb").read() == b"bin"
