# M2.1 — APKTool decode and Smali exploration

Companion to case `002-owned-android-static`. Baseline workbench: after DOCS-01.

**Important:** Running a script is not Smali proficiency. Exit criterion is a
teach-back: explain a real method's instructions without reading a scripted answer.

---

## 1. What is APKTool?

APKTool decodes an APK into a working tree: readable `AndroidManifest.xml`,
resources, and **Smali** (assembly-like text for Dalvik bytecode). It can also
rebuild later — **this milestone is decode-only** (no rebuild/re-sign).

Workbench wrapper:

```bash
.venv/bin/python scripts/python/srew_android/apktool_decode.py \
  "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk"
```

Raw output (gitignored): `local/android/002-owned-android-static/apktool/`

---

## 2. Why do we need it?

JADX shows approximate Java/Kotlin. Smali shows **what the DEX actually contains**.
When decompilers lie, mis-name, or collapse control flow, Smali is the ground truth
for bytecode-level reasoning.

---

## 3. What is Smali?

Smali is a human-readable representation of Dalvik bytecode instructions and
class structure (`.class`, `.super`, `.method`, registers, invokes).

---

## 4. DEX versus Smali

| Form | Role |
|------|------|
| DEX | Binary bytecode shipped in the APK (`classes*.dex`) |
| Smali | Text disassembly of that bytecode (one class per `.smali` file) |

APKTool “baksmali”s each DEX into `smali/`, `smali_classes2/`, …

---

## 5. APKTool versus JADX

| Tool | Strength |
|------|----------|
| APKTool | Faithful bytecode + resources + rebuild capability |
| JADX | Faster reading of Java/Kotlin-like structure |

Use both: JADX for orientation, Smali for proof.

---

## 6. Register model (v / p)

Dalvik methods use registers:

- **`p0`, `p1`, …** — parameters. For an instance method, **`p0` is `this`**.
- **`v0`, `v1`, …** — non-parameter locals (and sometimes overlapping naming
  depending on `.locals` / `.registers` mode).

In `MainActivity.onCreate`:

- `p0` = `MainActivity` instance (`this`)
- `p1` = `savedInstanceState` (`Bundle`)

`.locals 4` means four non-param local registers are reserved for the method body.

---

## 7. Method descriptors

Example:

```text
.method protected onCreate(Landroid/os/Bundle;)V
```

| Piece | Meaning |
|-------|---------|
| `onCreate` | Method name |
| `Landroid/os/Bundle;` | Parameter type `android.os.Bundle` (L…; = object) |
| `V` | Return type `void` |

Common types: `I` int, `Z` boolean, `V` void, `[B` byte array,
`Ljava/lang/String;` string.

---

## 8. Reading actual MainActivity Smali

**Location (this APK):**

`local/android/002-owned-android-static/apktool/smali_classes9/com/hearingcompanionlab/android/MainActivity.smali`

**Source Kotlin:**

```kotlin
override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    enableEdgeToEdge()
    setContent { ... }
}
```

**Decoded Smali (excerpt):**

```smali
.method protected onCreate(Landroid/os/Bundle;)V
    .locals 4
    .param p1, "savedInstanceState"    # Landroid/os/Bundle;

    invoke-super {p0, p1}, Landroidx/activity/ComponentActivity;->onCreate(Landroid/os/Bundle;)V

    move-object v0, p0
    check-cast v0, Landroidx/activity/ComponentActivity;
    const/4 v1, 0x3
    const/4 v2, 0x0
    invoke-static {v0, v2, v2, v1, v2}, Landroidx/activity/EdgeToEdge;->enable$default(...)V

    move-object v0, p0
    check-cast v0, Landroidx/activity/ComponentActivity;
    sget-object v1, Lcom/hearingcompanionlab/android/ComposableSingletons$MainActivityKt;->INSTANCE:...
    invoke-virtual {v1}, ...->getLambda-3$androidApp_debug()Lkotlin/jvm/functions/Function2;
    move-result-object v1
    invoke-static {v0, v2, v1, v3, v2}, Landroidx/activity/compose/ComponentActivityKt;->setContent$default(...)V

    return-void
.end method
```

### Line-by-line ideas

1. **`invoke-super {p0, p1}, …->onCreate`** — call superclass `onCreate` with
   `this` and the Bundle (Kotlin `super.onCreate(...)`).
2. **`move-object` / `check-cast`** — compiler noise to satisfy typing for
   `enableEdgeToEdge` / `setContent` extensions.
3. **`invoke-static … EdgeToEdge;->enable$default`** — Kotlin default-argument
   machinery for `enableEdgeToEdge()` (not a method you wrote by that name).
4. **`ComposableSingletons$MainActivityKt` + lambda** — Compose compiler turned
   your `@Composable` lambda into a generated singleton/lambda class.
5. **`invoke-static … setContent$default`** — `setContent { ... }`.
6. **`move-result-object`** — capture object return value into a register.
7. **`return-void`** — method ends (`Unit` / void).

**Handwritten vs generated:** You wrote three conceptual steps. Smali shows
extra casts, `$default` helpers, and Compose lambda classes. That is normal.

---

## 9. Source Kotlin versus compiled instructions

| Kotlin | Smali idea |
|--------|------------|
| `class MainActivity : ComponentActivity()` | `.super Landroidx/activity/ComponentActivity;` |
| `override fun onCreate(...)` | `.method protected onCreate(Landroid/os/Bundle;)V` |
| `super.onCreate(...)` | `invoke-super` |
| `enableEdgeToEdge()` | `invoke-static` to `EdgeToEdge;->enable$default` |
| `setContent { ... }` | lambda class + `setContent$default` |

---

## 10. Obfuscation and R8 — what *this* APK teaches

Hearing Companion `androidApp/build.gradle.kts`:

- `release { isMinifyEnabled = false }`
- Debug minify not enabled (default off)
- No ProGuard/R8 keep files referenced for this module

So this **debug APK is not a minified/obfuscated teaching target**.

You can still learn Smali syntax. You **cannot** practice reading R8-renamed
`a.b()` names or shrunk call graphs on this build.

R8 reminders (for later release experiments):

| Operation | Effect |
|-----------|--------|
| Obfuscation | Rename classes/methods |
| Shrinking | Remove unused code |
| Optimization | e.g. method inlining — call replaced by body |

Do not call every hard-to-read DEX “obfuscated.”

---

## 11. Practical commands

```bash
# Identity
shasum -a 256 "$APK"

# Decode (or use workbench wrapper)
apktool d "$APK" -o local/android/002-owned-android-static/apktool

# Find MainActivity
find local/android/002-owned-android-static/apktool -name 'MainActivity.smali'
```

**Never** use `-f` / force overwrite casually; the wrapper refuses silent overwrite.

---

## 12. Interview questions

1. What does APKTool produce that JADX does not emphasise?
2. In an instance method, what is `p0`?
3. What does `invoke-virtual` vs `invoke-static` vs `invoke-direct` mean?
4. What does `move-result` / `move-result-object` do?
5. Why might Smali show methods you did not type (Compose / `$default`)?
6. How do obfuscation, shrinking, and optimization differ under R8?
7. Why is a non-minified debug APK a poor obfuscation lab?

---

## Exercises (learner)

1. Open `MainActivity.smali` and explain `onCreate` aloud without the guide.
2. Locate `ComposableSingletons$MainActivityKt` and state why it exists.
3. Count `smali*` directories and relate them to DEX count from M2.0 inventory.
4. Confirm `assets/` absence matches inventory (`asset_entry_count: 0`).

**Demo status:** update `docs/PROJECT_STATUS.md` / JD roadmap only after a
successful teach-back — not after the tool exits 0.
