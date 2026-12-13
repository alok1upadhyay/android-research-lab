# Environment

Host and tool inventory for this lab. Versions below reflect a local audit on
**2026-12-12**. They are a snapshot, not a guarantee that your machine still
matches. Re-verify before each investigation and record the versions actually
used in the case notes.

## Host

| Item | Audit snapshot (2026-12-12) |
|------|------------------------------|
| OS | macOS 26.5.1 |
| Architecture | arm64 (Apple Silicon) |

Verify:

```bash
sw_vers
uname -m
```

## Java / JDK

| Item | Audit snapshot (2026-12-12) |
|------|------------------------------|
| JDK | OpenJDK 17.0.12 (Zulu) |

Verify:

```bash
java -version
```

## Python and package management

| Item | Audit snapshot (2026-12-12) |
|------|------------------------------|
| Python | 3.15.3 |
| pip | 26.3 |
| pipx | available; `frida-tools` installed via pipx |

Verify:

```bash
python3 --version
pip3 --version
pipx list
```

Note: avoid naming a Python package directory `frida` at the repository root.
This repository uses `hooks/` for Frida scripts so `import frida` is not shadowed.

## Android SDK, platform tools and emulator

| Item | Audit snapshot (2026-12-12) |
|------|------------------------------|
| `ANDROID_HOME` | `~/Library/Android/sdk` |
| ADB | 1.0.41 (platform-tools 35.0.2) |
| Emulator | present |
| Example AVDs | `Frida`, `Pixel_6a_API_36` |
| Platforms observed | android-30 … android-36 |
| Build-tools observed | 30.0.3 … 36.0.0 |

Verify:

```bash
echo "$ANDROID_HOME"
adb version
emulator -list-avds
adb devices -l
```

Always confirm the device serial before attaching debuggers or Frida.

## Static and dynamic analysis tools

| Tool | Audit snapshot (2026-12-12) |
|------|------------------------------|
| JADX / JADX GUI | 1.5.7 |
| APKTool | 2.12.1 |
| Frida CLI | 17.31.1 (via pipx / frida-tools) |

Verify:

```bash
jadx --version
jadx-gui --version || true
apktool --version
frida --version
frida-ps --version
```

## Optional tools (not required for bootstrap)

These were **not** installed at the audit snapshot. Add them when a case needs them
and update this table.

| Tool | Audit snapshot (2026-12-12) | Typical use |
|------|------------------------------|-------------|
| Ghidra | missing | Native / ELF reverse engineering |
| YARA | missing | Signature / pattern detection |
| MobSF | missing | Broad automated triage |
| Objection | missing | Runtime exploration helper |
| radare2 | missing | Disassembly / exploration |
| Androguard / LIEF | missing | Programmatic APK / binary parsing |

Docker was present (29.6.2) and may host optional services such as MobSF later.

Verify when installed:

```bash
command -v ghidra ghidraRun yara objection r2
docker --version
```

## Per-case recording

For every case, note at least:

- Host OS and architecture
- AVD or device serial and Android version / ABI
- JADX, APKTool and Frida versions (if used)
- Any optional tool versions actually used
