# biglinux-settings-samba

BigLinux's Samba setup for new systems, in place of `manjaro-settings-samba`:
Samba serves the folders people share from their file manager. A system
already installed keeps its Samba as it was.

## What it installs

- `usr/share/biglinux-settings-samba/smb.conf`, copied to
  `/etc/samba/smb.conf` when a system has none, as a new image does: usershares
  only, no home folders, no printers, logs in the journal. A login with a name
  that has no Samba password is a guest; a wrong password for an account that
  has one is refused. The comments in the file give each choice. An existing
  `smb.conf` is never replaced, by this package or its later versions; an
  installed system without one, where Samba was removed, gets this one with it.
- `sambashare` (sysusers.d) and `/var/lib/samba/usershare` (tmpfiles.d, mode
  1770): members of the group share folders they own.
- `biglinux-samba-shares.path` starts `biglinux-samba-shares.target` once a
  share file exists; the target pulls in `smb` and `nmb` (the computer's name).
  This package enables nothing: biglinux-livecd's installer enables the path
  unit, or `smb` itself, on a new system.
- `samba-password`, run through pkexec (`br.com.biglinux.samba-password.*`):
  says whether the caller's own account has a Samba password, or sets it.

The units and the helper came from biglinux-improve-compatibility, which
depends on this package so systems already installed keep them.

## Tests

`python3 -m pytest tests`; the `smb.conf` test needs Samba's `testparm`.
