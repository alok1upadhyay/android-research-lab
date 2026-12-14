# Notes — 002-owned-android-static (M2.0–M2.2)

## Tool versions (this host)

| Tool | Version |
|------|---------|
| aapt | Android Asset Packaging Tool, v0.2-13193326 (build-tools 36.0.0) |
| apksigner | 0.9 |
| apktool | 2.12.1 |
| jadx / jadx-gui | 1.5.7 |
| Python | 3.15.3 (project `.venv`) |
| apk_inventory | inventory_version 1.0.0 |
| apktool_decode | decode_version 1.0.0 |
| jadx_decompile | decompile_version 1.0.0 |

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
- Learner independent JADX call-chain teach-back (Demo not claimed yet)
- Controlled minified/obfuscated experiment APK (separate build)

### Commands

```bash
apktool d "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk" \
  -o local/android/002-owned-android-static/apktool

.venv/bin/python scripts/python/srew_android/apktool_decode.py \
  "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk"
# (wrapper refuses overwrite if apktool/ already populated)
```

## M2.2 — JADX decompile & User Profile call chain (2026-12-14)

| Field | Value |
|-------|-------|
| Input SHA-256 | `084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40` (verified) |
| Input used | Content-addressed `local/evidence/sha256/<sha256>` (Gradle `outputs/apk/debug/` absent on this host; hash identical) |
| JADX | 1.5.7 CLI + GUI available |
| Command | `jadx -d local/android/002-owned-android-static/jadx --show-bad-code <apk>` |
| Tool exit status | **3** — non-zero; sources still produced (not total failure) |
| Duration | ~18–21 s wall |
| Output (gitignored) | `$ANDROID_RESEARCH_LAB/local/android/002-owned-android-static/jadx` |
| Java files | 6096 (includes libraries) |
| MainActivity | `sources/…/android/MainActivity.java` present |

### JADX error-count terminology (do not conflate)

| Measure | Value | Unit / meaning |
|---------|-------|----------------|
| Tool error-event count | **225** | JADX CLI summary: `ERROR - finished with errors, count: 225` in `jadx-decompile-run-3978fbaffde9.log`. Process-level **error events**, not “files”. |
| Marked source files | **88** | Post-hoc scan of `jadx/sources/**/*.java` for `JADX ERROR` / `Method not decompiled`. Distinct **files**. All 88 are third-party (`kotlin*` / `kotlinx*` / similar). |
| Application / shared / app Compose marked files | **0** | Same marker scan under `com/hearingcompanionlab/**`. |
| `JADX ERROR` comment occurrences | **143** | String count inside sources (a file may contain multiple). Third unit. |

**Reconciliation:** 225 ≠ 88 ≠ 143. Different units. The saved log has **no per-event class list**, so available evidence **cannot** map each of the 225 events onto the 88 files. Do not claim they are the same count under two labels. Exit status **3** remains accurately recorded and is not minimized.

### Classes located (exact JADX paths under `jadx/sources/`)

| Role | Class | Module cue (`@Metadata`) |
|------|-------|---------------------------|
| Entry | `com/hearingcompanionlab/android/MainActivity.java` | `androidApp_debug` |
| DI-ish wiring | `…/android/AppContainer.java` | `androidApp_debug` |
| Route | `…/android/feature/userprofile/UserProfileRouteKt.java` | `androidApp_debug` |
| Screen | `…/android/feature/userprofile/UserProfileScreenKt.java` | `androidApp_debug` |
| ViewModel | `…/android/feature/userprofile/UserProfileViewModel.java` | `androidApp_debug` |
| Load use case | `…/shared/domain/usecase/LoadUserProfileUseCase.java` | `shared_debug` |
| Save use case | `…/shared/domain/usecase/SaveUserProfileUseCase.java` | `shared_debug` |
| Repository API | `…/shared/domain/repository/UserProfileRepository.java` | `shared_debug` |
| Repository impl | `…/shared/data/repository/UserProfileRepositoryImpl.java` | `shared_debug` |

Source correlation (owned HCL tree at `$HEARING_COMPANION_LAB`): matching `.kt` files
exist under `androidApp/…/userprofile/` and `shared/…/{domain,data}/`.

### Verified load path

| Hop | Evidence type | Evidence |
|-----|---------------|----------|
| VM ctor → `loadProfile()` | Direct | JADX `UserProfileViewModel` constructor |
| `loadProfile` → coroutine | Framework | `launch$default` + `UserProfileViewModel$loadProfile$1` (JADX + Smali) |
| Coroutine → `LoadUserProfileUseCase.invoke` | Direct (on field) | JADX suspend lambda; Smali invoke on use case |
| Use case → `UserProfileRepository.getProfile` | Direct (interface) | JADX + Smali `invoke-interface` |
| Impl returns `storedProfile` | Direct field | JADX/Smali/`UserProfileRepositoryImpl.kt` — **in-memory only** |

Route wiring: `UserProfileRoute` → `AppContainer` use cases → `ViewModel.Factory`
(JADX `UserProfileRouteKt` + Kotlin source).

### Verified save path

| Hop | Evidence type | Evidence |
|-----|---------------|----------|
| Screen `onSave` → actions row | Lambda/Compose | `UserProfileScreenKt` passes `onSave` |
| Route `onSave = viewModel::saveProfile` | Method-ref → synthetic Function0 | Kotlin source; JADX `UserProfileRouteKt$…$4$1` |
| `saveProfile()` validation + launch | Direct + coroutine | Blank name rejected; else `saveProfile$2` |
| Coroutine → `SaveUserProfileUseCase.invoke` | Direct | JADX + Smali |
| Use case → `saveProfile` on repository | Direct | JADX + Smali |
| Impl assigns `storedProfile` | Direct field write | In-memory; **not** disk/DB/network |

### Unresolved / caution

- Compose click → `onSave` is **callback**, not a static `invoke-virtual` from a
  single obvious Smali site without reading synthetic classes.
- JADX WARN / type-inference noise inside coroutine bodies — confirm with Smali
  for contested edges.
- Tool reported **225 error events**; **88** third-party files carry failure
  markers (0 app/shared). Do not equate those numbers. Investigate libraries
  only when those libraries are in scope.
- Independent learner Demo for call-chain teach-back: **not claimed**.

### Three-way excerpt (`LoadUserProfileUseCase.invoke`)

Kotlin: `suspend operator fun invoke() = userProfileRepository.getProfile()`

JADX: `return this.userProfileRepository.getProfile(continuation);`

Smali: `iget-object` repository field → `invoke-interface …->getProfile(Continuation)`.

### Commands

```bash
jadx --version   # 1.5.7
jadx-gui --version

.venv/bin/python scripts/python/srew_android/jadx_decompile.py \
  local/evidence/sha256/084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40
# refuses overwrite if jadx/ already populated; use --force only deliberately
```
