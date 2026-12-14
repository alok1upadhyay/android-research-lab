# Plan — 002-owned-android-static (M2.0)

## Hypotheses

1. If the owned debug APK is a valid Android package ZIP, inventory will report
   AndroidManifest.xml, one or more DEX files, and resources without requiring
   extraction of the archive to disk.
2. If Kotlin source declares `applicationId`, SDK levels, and Compose, aapt
   badging / ZIP contents should be consistent with those build settings
   (allowing for merged library contributions).
3. No vulnerability confirmation is expected in M2.0; observations only.

## Methods

| Step | Method | Tool | Expected artefact |
|------|--------|------|-------------------|
| 1 | Hash APK | `hash_sample.py` / inventory | SHA-256 |
| 2 | ZIP structure inventory | `apk_inventory.py` | `local/android/002-…/raw/` |
| 3 | Package metadata | `aapt dump badging` | package/sdk/perms |
| 4 | Signing | `apksigner verify --print-certs` | cert digest / DN |
| 5 | Source vs APK compare | manual notes | `notes.md` |

## Success criteria

- [x] Reproducible inventory JSON for the APK under study
- [x] Sanitised metadata without absolute host paths
- [x] Source vs APK comparison documented
- [ ] No Claims elevated to `confirmed` without M1.5 gate (none expected)

## Non-goals

- APKTool / Smali / JADX automation (M2.1+)
- Dynamic instrumentation
- Declaring vulnerabilities from inventory alone
