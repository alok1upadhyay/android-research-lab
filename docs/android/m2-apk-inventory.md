# M2.0 — APK inventory: learning guide

This guide teaches what an APK *is*, what the inventory tool reveals, and how to
compare Kotlin source intent with compiled package reality.

Workbench utility:

```bash
.venv/bin/python scripts/python/srew_android/apk_inventory.py \
  "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk"
```

---

## 1. What an APK actually is

### Concept

An **APK** (Android Package) is the installable package format for Android apps.
On disk it is primarily a **ZIP archive** with a conventional internal layout.

### Why it exists

Android devices need a single deliverable that carries code, resources, the
manifest, native libraries, and a cryptographic signature so the OS can verify
integrity before install.

### What to inspect

- File type: ZIP (`file app.apk`, or Python `zipfile.is_zipfile`)
- Entry list: `unzip -l app.apk`
- Do **not** confuse “ZIP” with “safe to extract and run blindly”

### Interview explanation

> An APK is a signed ZIP that packages Dalvik/ART bytecode (DEX), resources, the
> AndroidManifest, optional native `.so` libraries, and metadata. Reverse
> engineering starts by inventorying those members before decompiling.

### Common mistake

Assuming the filename (`*-debug.apk`) proves build type. Prefer certificate DN /
build indicators from `apksigner`.

---

## 2. Inside the ZIP: Manifest, DEX, resources, assets, native libs

| Member | Role |
|--------|------|
| `AndroidManifest.xml` | Binary XML declaring components, permissions, SDK requirements (merged) |
| `classes*.dex` | Dalvik Executable bytecode the runtime runs |
| `resources.arsc` + `res/` | Compiled resources (layouts, strings, drawables, …) |
| `assets/` | Raw files packaged as-is (may be absent) |
| `lib/<abi>/*.so` | Native libraries per CPU ABI (may be absent) |
| `META-INF/` | Signature / metadata related files |

### Why multiple DEX files?

The original DEX format had method/field limits. Modern apps use **multidex**:
`classes.dex`, `classes2.dex`, … Many DEX files often come from **app code plus
large dependency graphs** (e.g. Compose), not only “huge hand-written code”.

### Resources vs assets vs native libraries

- **Resources (`res/`, `resources.arsc`)**: processed by Android resource tooling;
  referenced by IDs.
- **Assets (`assets/`)**: opaque blobs read by path; optional.
- **Native libs (`lib/`)**: machine code; ABI folders like `arm64-v8a`.

### Practical commands

```bash
unzip -l "$APK" | head
unzip -l "$APK" | rg 'classes.*\.dex|AndroidManifest|lib/|assets/'
```

**Expected:** listing of members and sizes.
**Interpret:** count DEX; note whether `assets/` or `lib/` exist.
**Mistake:** assuming every APK has native code or assets.

---

## 3. Android build pipeline (source → APK)

```text
Kotlin/Java source
  → kotlinc / javac
  → JVM bytecode (.class)
  → D8 (and optionally R8 shrink/obfuscate)
  → DEX
Resource sources (XML, etc.)
  → aapt2 compile/link
  → resources.arsc + res/
Manifests (app + libraries)
  → manifest merger
  → final AndroidManifest.xml
Package + sign
  → APK
```

### Why this matters for reverse engineering

Decompilers recover *approximate* source from DEX. The APK is the ground truth of
what was shipped. Source and APK can diverge after rebuilds—always re-hash.

### Interview explanation

> D8 converts Java bytecode to DEX. R8 can shrink and obfuscate. aapt2 packages
> resources. The manifest merger combines the app manifest with library manifests,
> which is why library components appear even when your source manifest is tiny.

---

## 4. Signing: debug vs release

### Concept

APKs are signed so Android can detect tampering and identify the signing key.

### Commands

```bash
apksigner verify --print-certs --verbose "$APK"
```

**Expected:** “Verifies” (or failure), certificate DN, SHA-256 digest of the cert.
**Interpret:** `CN=Android Debug` strongly indicates the **Android debug keystore**.
**Limitation:** inventory labels this as an *indicator*, not a philosophical proof
of “this will never be production”. A release build would normally use a
different certificate.

### Why debug ≠ production release

Debug builds often enable tooling (e.g. Compose Preview activities), disable
minification, and use the publicly known debug trust model. Security conclusions
must state the build variant under study.

---

## 5. Manifest: source vs merged

### Source manifest (developer-authored)

Example intent: one launcher `MainActivity`, minimal permissions.

### Merged manifest (in the APK)

Build tools merge **library** manifests. Debug Compose tooling may contribute
`PreviewActivity`. AndroidX libraries may contribute providers/receivers.

### Exported components

`android:exported=true` means other apps on the device may be able to start that
component (subject to intent filters and permissions).

**Important:** exported ≠ automatically a vulnerability. Vulnerability research
requires a threat model, reachable path, and demonstrable impact.

### Permissions

`aapt dump badging` lists `uses-permission` entries. Absence of `INTERNET` is a
package fact for that APK—not proof the app will never gain it in a future build.

```bash
aapt dump badging "$APK" | rg 'package:|sdkVersion|targetSdk|uses-permission|launchable-activity|application-label'
```

---

## 6. Workbench inventory exercise (8-part template)

### Exercise A — Prove it is a ZIP

1. **Concept:** APK packaging
2. **Why:** inventory without trusting the extension alone
3. **Command:** `file "$APK"` / Python `zipfile.is_zipfile`
4. **Does:** identifies ZIP container
5. **Expected:** Zip archive / valid ZIP
6. **Interpret:** safe to list members
7. **Mistake:** extracting everything into Git
8. **Interview:** APK is a ZIP with Android conventions + signature

### Exercise B — List DEX and libs

1. **Concept:** bytecode and native payloads
2. **Why:** know where code lives before JADX/APKTool
3. **Command:** inventory tool or `unzip -l`
4. **Does:** enumerates `classes*.dex` and `lib/**`
5. **Expected:** one or more DEX; libs optional
6. **Interpret:** multidex common with modern UI stacks
7. **Mistake:** treating DEX count as “complexity score”
8. **Interview:** ART runs DEX; `.so` files are ABI-specific native code

### Exercise C — Badging vs Gradle

1. **Concept:** package identity
2. **Why:** bind research notes to applicationId/version
3. **Command:** `aapt dump badging`
4. **Does:** prints package, SDK, label, permissions, launchable activity
5. **Expected:** aligns with `applicationId` / `minSdk` / `targetSdk` / `versionName`
6. **Interpret:** mismatches mean wrong APK or rebuild drift
7. **Mistake:** hard-coding expected values into tests against the real APK
8. **Interview:** badging reads packaged metadata, not your Gradle file

### Exercise D — Certificates

1. **Concept:** signature verification
2. **Why:** integrity + signing identity
3. **Command:** `apksigner verify --print-certs`
4. **Does:** verifies signature schemes and prints cert digests
5. **Expected:** verifies; debug DN for debug builds
6. **Interpret:** record cert SHA-256 in notes
7. **Mistake:** calling a file “release” because it is named release
8. **Interview:** Android checks signatures on install/update

---

## 7. Source facts vs APK facts vs hypotheses

| Kind | Example |
|------|---------|
| Source fact | `build.gradle.kts` sets `applicationId` and Compose dependencies |
| APK fact | badging reports package name; ZIP contains N DEX files |
| Hypothesis (not a finding) | `allowBackup=true` might matter for backup attacks — investigate later |
| Not a finding | Library `PreviewActivity` exists on a debug Compose APK |
| Not proven by inventory | Domain BLE interfaces in KMP shared code ⇒ BLE stack in APK |

---

## 8. Safety

- Inventory is **read-only**: no install, no execution, no re-sign.
- Raw outputs stay under gitignored `local/android/`.
- Committed metadata must use `$HEARING_COMPANION_LAB` style paths.
