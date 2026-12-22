import hashlib
import io
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

import updater


class UpdaterTests(unittest.TestCase):
    def test_rpm_installation_uses_dnf_instead_of_deb_self_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / ".rpm-managed"
            marker.touch()
            with patch.object(updater, "RPM_MANAGED_MARKER", marker), patch.dict(
                os.environ, {}, clear=True
            ), patch.object(updater, "download_file") as download:
                self.assertEqual(updater.detect_install_mode(), "rpm")
                info = updater.ReleaseInfo("v2.2.0", "2.2.0", "", "", {})
                with self.assertRaisesRegex(RuntimeError, "dnf upgrade"):
                    updater.perform_update(info)
                download.assert_not_called()

    def test_appimage_takes_precedence_over_rpm_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / ".rpm-managed"
            marker.touch()
            with patch.object(updater, "RPM_MANAGED_MARKER", marker), patch.dict(
                os.environ, {"APPIMAGE": "/tmp/dinstall.AppImage"}
            ):
                self.assertEqual(updater.detect_install_mode(), "appimage")

    def test_semantic_version_comparison(self):
        self.assertTrue(updater.is_newer_version("2.0.6", "2.1.0"))
        self.assertTrue(updater.is_newer_version("2.0.6", "v2.1.0"))
        self.assertFalse(updater.is_newer_version("2.1.0", "2.1.0"))
        self.assertFalse(updater.is_newer_version("2.1.0", "2.0.6"))
        self.assertFalse(updater.is_newer_version("2.1.2", "2.1.2-rc.1"))
        self.assertTrue(updater.is_newer_version("2.1.2-rc.2", "2.1.2"))
        self.assertTrue(updater.is_newer_version("2.1.2-rc.2", "2.1.2-rc.10"))
        self.assertFalse(updater.is_newer_version("2.1.2", "2.1.2+build.9"))
        with self.assertRaises(ValueError):
            updater.parse_version("v2.1.2-rc.01")

    def test_source_not_misidentified_when_other_system_install_exists(self):
        with patch.dict(os.environ, {}, clear=True), \
             patch.object(updater.shutil, "which", return_value="/usr/bin/dpkg"), \
             patch.object(updater.subprocess, "run") as run:
            self.assertEqual(updater.detect_install_mode(), "source")
            run.assert_not_called()

    def test_network_and_rate_limit_errors_are_explicit(self):
        rate_limit = urllib.error.HTTPError("https://example.com", 403, "rate", {"X-RateLimit-Remaining": "0"}, None)
        for error, message in [(urllib.error.URLError("offline"), "pobrać"), (rate_limit, "Limit GitHub")]:
            with self.subTest(error=error), patch.object(updater.urllib.request, "urlopen", side_effect=error):
                with self.assertRaisesRegex(RuntimeError, message):
                    updater.check_for_update("2.1.2", force=True)

    def test_invalid_release_is_not_treated_as_current(self):
        for data in ([], {"tag_name": "garbage", "assets": []}, {"tag_name": "v2.2.0", "assets": None}):
            with self.subTest(data=data), patch.object(updater.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(data).encode())):
                with self.assertRaises(RuntimeError):
                    updater.check_for_update("2.1.2", force=True)

    def test_api_comparison_against_current_release(self):
        for tag, expected in (("v2.1.1", False), ("v2.1.2", False), ("v2.1.3", True), ("v2.1.3-rc.1", True)):
            payload = {"tag_name": tag, "assets": []}
            with self.subTest(tag=tag), \
                 patch.object(updater.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(payload).encode())), \
                 patch.object(updater, "_save_cached_release"):
                self.assertEqual(updater.check_for_update("2.1.2", force=True).update_available, expected)

    def test_missing_asset_fails_before_download(self):
        info = updater.ReleaseInfo("v2.2.0", "2.2.0", "", "", {"SHA256SUMS.txt": "https://example.com/sums"})
        for mode in ("deb", "appimage"):
            with self.subTest(mode=mode), patch.object(updater, "detect_install_mode", return_value=mode), \
                 patch.object(updater, "download_file") as download:
                with self.assertRaisesRegex(RuntimeError, "Brak"):
                    updater.perform_update(info)
                download.assert_not_called()

    def test_appimage_replacement_requires_matching_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "old.AppImage"
            target.write_bytes(b"old")
            info = updater.ReleaseInfo("v2.2.0", "2.2.0", "", "", {
                "SHA256SUMS.txt": "sums", "dinstall-x86_64.AppImage": "asset"
            })
            digest = hashlib.sha256(b"new").hexdigest()

            def download(url, dest, *_args):
                dest.write_bytes((digest + "  dinstall-x86_64.AppImage\n").encode() if url == "sums" else b"new")
                return dest

            with patch.dict(os.environ, {"APPIMAGE": str(target)}), patch.object(updater, "download_file", side_effect=download):
                self.assertTrue(updater.perform_update(info, restart_appimage=False))
            self.assertEqual(target.read_bytes(), b"new")
            self.assertEqual(target.with_suffix(".AppImage.bak").read_bytes(), b"old")

    def test_bad_checksum_does_not_replace_appimage(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "old.AppImage"
            target.write_bytes(b"old")
            info = updater.ReleaseInfo("v2.2.0", "2.2.0", "", "", {
                "SHA256SUMS.txt": "sums", "dinstall-x86_64.AppImage": "asset"
            })

            def download(url, dest, *_args):
                dest.write_bytes(("0" * 64 + "  dinstall-x86_64.AppImage\n").encode() if url == "sums" else b"new")
                return dest

            with patch.dict(os.environ, {"APPIMAGE": str(target)}), patch.object(updater, "download_file", side_effect=download):
                with self.assertRaisesRegex(RuntimeError, "SHA256"):
                    updater.perform_update(info, restart_appimage=False)
            self.assertEqual(target.read_bytes(), b"old")

    def test_deb_update_invokes_apt_without_shell(self):
        content = b"deb"
        digest = hashlib.sha256(content).hexdigest()
        info = updater.ReleaseInfo("v2.2.0", "2.2.0", "", "", {
            "SHA256SUMS.txt": "sums", "dinstall_amd64.deb": "deb"
        })

        def download(url, dest, *_args):
            dest.write_bytes((digest + "  dinstall_amd64.deb\n").encode() if url == "sums" else content)
            return dest

        with patch.object(updater, "detect_install_mode", return_value="deb"), \
             patch.object(updater, "download_file", side_effect=download), \
             patch.object(updater.os, "geteuid", return_value=1000), \
             patch.object(updater.subprocess, "run") as run:
            run.return_value.returncode = 0
            self.assertTrue(updater.perform_update(info))
        self.assertEqual(run.call_args.args[0][:4], ["sudo", "apt-get", "install", "-y"])

    def test_verify_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "dinstall_amd64.deb"
            content = b"dummy deb payload"
            target.write_bytes(content)
            digest = hashlib.sha256(content).hexdigest()
            checksums = f"{digest}  dinstall_amd64.deb\n"
            self.assertTrue(updater.verify_sha256(target, checksums, "dinstall_amd64.deb"))
            self.assertFalse(updater.verify_sha256(target, "0" * 64 + "  dinstall_amd64.deb\n", "dinstall_amd64.deb"))
            self.assertFalse(updater.verify_sha256(target, checksums, "other.deb"))

    def test_check_for_update_uses_api_and_cache(self):
        payload = {
            "tag_name": "v2.1.0",
            "body": "- Nowy system aktualizacji",
            "html_url": "https://github.com/DevLabStudy/dinstall-cli/releases/tag/v2.1.0",
            "assets": [
                {"name": "dinstall_amd64.deb", "browser_download_url": "https://example.com/deb"},
                {"name": "SHA256SUMS.txt", "browser_download_url": "https://example.com/sums"},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            cache_path = Path(tmp) / "update_check.json"
            fake_resp = io.BytesIO(json.dumps(payload).encode("utf-8"))
            fake_resp.__enter__ = lambda s: s
            fake_resp.__exit__ = lambda s, *args: None

            with patch("updater.cache_file_path", return_value=cache_path), patch(
                "updater.urllib.request.urlopen", return_value=fake_resp
            ) as mock_urlopen:
                info = updater.check_for_update("2.0.6", force=True)
                self.assertIsNotNone(info)
                self.assertTrue(info.update_available)
                self.assertEqual(info.version, "2.1.0")
                self.assertEqual(mock_urlopen.call_count, 1)

                # Second call without force should hit cache
                cached = updater.check_for_update("2.0.6", force=False)
                self.assertIsNotNone(cached)
                self.assertTrue(cached.update_available)
                self.assertEqual(mock_urlopen.call_count, 1)


if __name__ == "__main__":
    unittest.main()
