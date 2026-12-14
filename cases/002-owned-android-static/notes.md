# Notes — 002-owned-android-static (M2.0 + M2.1)

## Tool versions (this host)

| Tool | Version |
|------|---------|
| aapt | Android Asset Packaging Tool, v0.2-13193326 (build-tools 36.0.0) |
| apksigner | 0.9 |
| apktool | 2.12.1 |
| Python | 3.15.3 (project `.venv`) |
| apk_inventory | inventory_version 1.0.0 |
| apktool_decode | decode_version 1.0.0 |

## Verified APK facts (re-measured)

| Fact | Value |
|------|-------|
| SHA-256 | `084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40` |
| Size | 9511288 bytes |
| Valid ZIP | yes (150 file entries; ~24.3 MiB uncompressed) |
| DEX count | **11** (`classes.dex` … `classes11.dex`) |
| Assets | **0** |
| Native libs | **4** files — only `libandroidx.graphics.path.so` per ABI |
| ABIs | arm64-v8a, armeabi-v7a, x86, x86_64 |
| Manifest / resources.arsc | present |
| Package | `com.hearingcompanionlab.android` |
| versionName / versionCode | `0.1.0` / `1` |
| minSdk / targetSdk | 26 / 35 |
| Label | Hearing Companion Lab |
| Permissions | app-private `DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` only — **no INTERNET** |
| Launchable | `com.hearingcompanionlab.android.MainActivity` (xmltree fallback; badging incomplete) |
| Signature | verifies; **Android Debug** DN; cert SHA-256 `3e25ff9b…c73393`; v2 scheme |

## Source facts (Kotlin project — not the APK)

| Fact | Value |
|------|-------|
| Repo | `$HEARING_COMPANION_LAB` (unchanged) |
| applicationId | `com.hearingcompanionlab.android` |
| minSdk / targetSdk / compileSdk | 26 / 35 / 35 |
| UI | Jetpack Compose enabled |
| Source manifest | exported `MainActivity`; `allowBackup=true`; system default icon |
| BLE | Domain interfaces/fakes in shared `commonMain`/`commonTest` — **no** `androidMain` BLE stack in this tree |
| Network deps | No OkHttp/Ktor/Retrofit in `androidApp` Gradle deps |

## Source vs APK comparison

| Topic | Source intent | APK observation | Match? |
|-------|---------------|-----------------|--------|
| applicationId | Gradle `applicationId` | badging package name | Yes |
| SDK levels | min 26 / target 35 | badging sdk/target | Yes |
| Version | 0.1.0 / 1 | badging | Yes |
| Compose | dependencies present | Multidex (11 DEX) consistent with large UI stack; not proof by itself | Compatible |
| Launcher activity | `.MainActivity` exported | MainActivity in merged manifest | Yes |
| INTERNET | not requested | not in badging permissions | Yes |
| BLE runtime | not implemented on Android yet | no BLE permissions; no app-authored BLE `.so` | Consistent |
| Backup | `allowBackup=true` | not fully evaluated in M2.0 | Hypothesis only |
| Debug signing | debug APK path | Android Debug certificate | Yes |

## aapt limitation (learning note)

`aapt dump badging` exited **1** because the source manifest uses
`@android:drawable/sym_def_app_icon` and aapt reported a missing icon attribute
reference. Package/sdk/permission lines were still emitted. Launchable activity
was recovered with `aapt dump xmltree … AndroidManifest.xml`.

**Interview takeaway:** tooling can partially fail and still yield usable
metadata—record exit status and fallbacks; do not silently invent fields.

## Security observations vs vulnerabilities

| Observation | Classification |
|-------------|----------------|
| Debug-signed training APK | Expected for this case — **not** a vuln finding |
| Multidex / library native `.so` | Structural fact — **not** a vuln |
| No INTERNET permission | Package fact — **not** a vuln |
| `allowBackup=true` in source | **Hypothesis** for later component/backup review |
| Merged library exported components (PreviewActivity, etc.) | Inventory topic for M2.3 — **not** automatic vulns |
| Domain BLE types in shared code | **Not** evidence BLE is shipped in this APK |

**No vulnerability Claims were created in M2.0.**

## Commands used

```bash
.venv/bin/python scripts/python/srew_android/apk_inventory.py \
  "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk"

.venv/bin/python scripts/python/hash_sample.py \
  "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk"
```

Raw outputs (gitignored): `local/android/002-owned-android-static/raw/`

## M2.1 — APKTool decode & Smali (2026-12-14)

| Field | Value |
|-------|-------|
| Input SHA-256 | `084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40` (verified) |
| Command | `apktool d … -o local/android/002-owned-android-static/apktool` |
| Exit status | 0 |
| APKTool | 2.12.1 |
| Output (gitignored) | `$ANDROID_RESEARCH_LAB/local/android/002-owned-android-static/apktool` |
| MainActivity Smali | `smali_classes9/com/hearingcompanionlab/android/MainActivity.smali` |
| assets/ | absent (matches inventory) |
| smali* dirs | 11 (matches 11 DEX) |

### R8 / minify (HCL androidApp — read-only)

| Build type | `isMinifyEnabled` |
|------------|-------------------|
| debug | not set → default **false** |
| release | **false** explicitly |

No module ProGuard/R8 keep files referenced. This APK teaches **readable Smali**, not
obfuscation/shrinking/optimization labs. R8 method inlining is a separate
optimization concept for later minified builds.

### Kotlin → Smali (MainActivity.onCreate)

Source calls: `super.onCreate` → `enableEdgeToEdge()` → `setContent { … }`.

Smali shows: `invoke-super` onCreate; `EdgeToEdge;->enable$default` (Kotlin defaults);
`ComposableSingletons$MainActivityKt` lambda + `setContent$default` (Compose compiler).
Registers: `p0`=this, `p1`=Bundle; `.locals 4`.

### Unresolved / next

- Learner teach-back of `onCreate` Smali (Demo not claimed yet)
- JADX correlation (M2.2)
- Controlled minified/obfuscated experiment APK (separate build)

### Commands

```bash
apktool d "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk" \
  -o local/android/002-owned-android-static/apktool

.venv/bin/python scripts/python/srew_android/apktool_decode.py \
  "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk"
# (wrapper refuses overwrite if apktool/ already populated)
```
