# Plan — 002-owned-android-static (M2.0 + M2.1)

## Hypotheses

1. If the owned debug APK is a valid Android package ZIP, inventory will report
   AndroidManifest.xml, one or more DEX files, and resources without requiring
   extraction of the archive to disk.
2. If Kotlin source declares `applicationId`, SDK levels, and Compose, aapt
   badging / ZIP contents should be consistent with those build settings
   (allowing for merged library contributions).
3. If APKTool decodes the same APK, Smali for `MainActivity` will reflect the
   handwritten `onCreate` plus Kotlin/Compose compiler machinery.
4. No vulnerability confirmation is expected in M2.0/M2.1; observations only.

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

## Success criteria

- [x] Reproducible inventory JSON for the APK under study
- [x] Sanitised metadata without absolute host paths
- [x] Source vs APK comparison documented
- [x] APKTool decode with verified input hash and recorded tool version
- [x] MainActivity Smali located and compared to Kotlin (notes + guide)
- [ ] Learner teach-back of `onCreate` Smali (Demo — pending human)
- [ ] No Claims elevated to `confirmed` without M1.5 gate (none expected)

## Non-goals

- JADX automation (M2.2)
- Rebuild/re-sign
- Dynamic instrumentation
- Declaring vulnerabilities from inventory/Smali alone
- Obfuscation practice on this non-minified debug APK
