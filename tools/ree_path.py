"""Where ree is, for the tools that run it (wiki/systems/offline-tools.md).

Two builds can be on this PC. Ours, built from the checkout beside this repository on its shark-evolution branch,
has what the release lacks: both sides in one run (--run-context both), a session's ReadLine, InputAction's state,
a blocky R15 rig, IsPlaying, and two fixes (DataModel globals read live, ToAxisAngle at a half turn). The release is
the one Rokit installs from rokit.toml. SE_REE names any other.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OURS = os.path.join(os.path.dirname(ROOT), "roblox-engine-emulator", "target", "release", "ree.exe")
RELEASE = os.path.join(os.path.expanduser("~"), ".rokit", "bin", "ree.exe")
BUILD = "RUSTUP_TOOLCHAIN=1.90.0 cargo build --release, in ../roblox-engine-emulator on its shark-evolution branch"


def find(ours: bool = False) -> str:
    """The ree to run: SE_REE, else our build, else the release. With `ours`, the release won't do."""
    named = os.environ.get("SE_REE")
    if named:
        return named
    if os.path.isfile(OURS):
        return OURS
    if ours:
        sys.exit("This needs our build of ree, which isn't at %s.\nBuild it: %s." % (OURS, BUILD))
    if os.path.isfile(RELEASE):
        return RELEASE
    sys.exit("ree isn't installed: run `rokit install`, or build ours (%s)." % BUILD)
