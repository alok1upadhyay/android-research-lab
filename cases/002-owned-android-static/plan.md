# Plan — 002-owned-android-static (M2.0–M2.2)

## Hypotheses

1. If the owned debug APK is a valid Android package ZIP, inventory will report
   AndroidManifest.xml, one or more DEX files, and resources without requiring
   extraction of the archive to disk.
2. If Kotlin source declares `applicationId`, SDK levels, and Compose, aapt
   badging / ZIP contents should be consistent with those build settings
   (allowing for merged library contributions).
3. If APKTool decodes the same APK, Smali for `MainActivity` will reflect the
   handwritten `onCreate` plus Kotlin/Compose compiler machinery.
4. If JADX decompiles the same APK, User Profile domain/UI types remain
   discoverable by name (minify off) and load/save can be traced to an
   in-memory repository implementation.
5. No vulnerability confirmation is expected in M2.0–M2.2; observations only.

## Methods

| Step | Method | Tool | Expected artefact |
|------|--------|------|-------------------|
| 1 | Hash APK | `hash_sample.py` / inventory | SHA-256 |
| 2 | ZIP structure inventory | `apk_inventory.py` | `local/android/002-…/raw/` |
| 3 | Package metadata | `aapt dump badging` | package/sdk/perms |
| 4 | Signing | `apksigner verify --print-certs` | cert digest / DN |
| 5 | Source vs APK compare | manual notes | `notes.md` |
| 6 | APKTool decode | `apktool` / `apktool_decode.py` | `local/…/apktool/` |
| 7 | Smali vs Kotlin | manual teach-back | `notes.md` + learning guide |
| 8 | JADX decompile | `jadx` / `jadx_decompile.py` | `local/…/jadx/` |
| 9 | Call-chain reconstruction | JADX + Smali + Kotlin correlation | `notes.md` + M2.2 guide |

## Success criteria

- [x] Reproducible inventory JSON for the APK under study
- [x] Sanitised metadata without absolute host paths
- [x] Source vs APK comparison documented
- [x] APKTool decode with verified input hash and recorded tool version
- [x] MainActivity Smali located and compared to Kotlin (notes + guide)
- [x] JADX decompile with verified input hash and recorded tool version
- [x] User Profile load/save paths reconstructed with evidence per hop
- [ ] Learner independent call-chain teach-back (Demo — pending human)
- [ ] No Claims elevated to `confirmed` without M1.5 gate (none expected)

## Non-goals

- Frida / dynamic execution
- Rebuild/re-sign
- Declaring vulnerabilities from static readability alone
- Obfuscation practice on this non-minified debug APK
- Component/IPC deep dive (later milestone)
