"""The smb.conf a new system gets, and an installed system keeping its own.

Guards: security refusal: Samba changes no Unix password, maps no wrong password
to a guest and serves no home folder. Persisted data: an installed system's
smb.conf is never replaced."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
SMB_CONF = (
    REPOSITORY / "biglinux-settings-samba/usr/share/biglinux-settings-samba/smb.conf"
)
INSTALL = REPOSITORY / "pkgbuild/biglinux-settings-samba.install"


class SmbConfTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("testparm"), "needs samba's testparm")
    def test_samba_reads_the_policy(self):
        result = subprocess.run(
            ["testparm", "-s", "-l", str(SMB_CONF)],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        settings = dict(
            line.strip().split(" = ", 1)
            for line in result.stdout.splitlines()
            if " = " in line
        )
        sections = [line for line in result.stdout.splitlines() if line.startswith("[")]
        self.assertEqual(sections, ["[global]"])
        self.assertEqual(settings["map to guest"], "Bad User")
        self.assertEqual(settings["usershare path"], "/var/lib/samba/usershare")
        self.assertNotIn("unix password sync", settings)
        self.assertNotIn("server min protocol", settings)


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="settings-samba-install-")
        self.addCleanup(temp.cleanup)
        self.conf = Path(temp.name) / "etc/samba/smb.conf"
        self.script = (
            INSTALL.read_text()
            .replace("/etc/samba/smb.conf", str(self.conf))
            .replace("/usr/share/biglinux-settings-samba/smb.conf", str(SMB_CONF))
        )

    def post_install(self):
        subprocess.run(
            ["bash", "-c", f"{self.script}\npost_install"], check=True, timeout=30
        )

    def test_new_system_gets_the_policy(self):
        self.post_install()
        self.assertEqual(self.conf.read_text(), SMB_CONF.read_text())
        self.assertEqual(self.conf.stat().st_mode & 0o777, 0o644)

    def test_installed_conf_kept(self):
        self.conf.parent.mkdir(parents=True)
        self.conf.write_text("[global]\n   workgroup = HOME\n")
        self.post_install()
        self.assertEqual(self.conf.read_text(), "[global]\n   workgroup = HOME\n")
