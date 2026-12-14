# M2.2 — JADX decompilation and application logic reconstruction

Companion to case `002-owned-android-static`. Workbench baseline: after M2.1
(`cb85cd3`).

**Important:** Decompiling an APK is not the same as reconstructing architecture.
Exit criterion for learning: explain a verified load/save path with evidence for
each hop, and say when a hop is coroutine/lambda/framework indirection rather
than a direct invoke.

---

## 1. What is JADX?

JADX decompiles DEX (and APK/AAB/etc.) into approximate Java (or JSON). It
supports class navigation, full-text search, and find-usages in the GUI.

Workbench wrapper:

```bash
.venv/bin/python scripts/python/srew_android/jadx_decompile.py \
  "$HEARING_COMPANION_LAB/androidApp/build/outputs/apk/debug/androidApp-debug.apk"
# or the content-addressed evidence copy under local/evidence/sha256/<sha256>
```

Raw output (gitignored): `local/android/002-owned-android-static/jadx/`

CLI used in this lab: **jadx 1.5.7** (`jadx-gui` also present). Inputs include
`.apk`, `.dex`, `.jar`, `.class`, `.smali`, `.aab`, and related formats.
Primary flag: `-d` / `--output-dir`.

---

## 2. Why use JADX after APKTool?

| Tool | Strength |
|------|----------|
| APKTool / Smali | Ground truth for bytecode; registers; exact invokes |
| JADX | Fast navigation of packages, methods, strings, call relationships |

Use JADX to **find and read** application logic. Fall back to Smali when JADX
shows WARN comments, broken control flow, or suspicious reconstructions.

---

## 3. Decompiled Java versus original Kotlin

On this owned debug APK (R8 minify off), class and method names largely match
source. Differences still appear:

- `suspend` → Java methods taking `Continuation`
- `operator fun invoke` → `invoke(...)`
- Coroutines → `SuspendLambda` inner classes (`loadProfile$1`, `saveProfile$2`)
- Compose → `*Kt` classes, synthetic lambdas, recomposition machinery
- Metadata annotations retain original `.kt` filenames (`compiled from: …`)

Module clues in `@Metadata`: `androidApp_debug` vs `shared_debug`.

---

## 4. Class and package navigation

Application code under:

```
jadx/sources/com/hearingcompanionlab/
  android/          ← androidApp (UI, ViewModel, AppContainer)
  shared/           ← KMP shared (domain + data)
```

Start points that worked on this APK:

- `com.hearingcompanionlab.android.MainActivity`
- `…android.feature.userprofile.UserProfileRouteKt`
- `…android.feature.userprofile.UserProfileViewModel`
- `…shared.domain.usecase.LoadUserProfileUseCase` / `SaveUserProfileUseCase`
- `…shared.domain.repository.UserProfileRepository` (interface)
- `…shared.data.repository.UserProfileRepositoryImpl`

---

## 5. Searching strings and methods

Useful strings observed in reconstructed UI/ViewModel code:

- `"Profile loaded."` / `"Profile saved."` / `"No saved profile yet."`
- `"Display name must not be blank."`

Search those in JADX GUI or `rg` over `jadx/sources/` to land in
`UserProfileViewModel` without knowing the package a priori.

---

## 6. Find Usage / cross-references

From `LoadUserProfileUseCase.invoke`, find callers → ViewModel coroutine
`loadProfile$1`. From `UserProfileRepository.getProfile`, find interface
implementations → `UserProfileRepositoryImpl`.

When GUI find-usage is unavailable, `rg` method names across `sources/` and
confirm with Smali `invoke-*` sites.

---

## 7. Caller versus callee

| Term | Meaning |
|------|---------|
| Caller | Code that invokes a method |
| Callee | Method being invoked |

Example: `LoadUserProfileUseCase.invoke` **calls** (callee)
`UserProfileRepository.getProfile`. The ViewModel coroutine **calls**
`loadUserProfile.invoke`.

---

## 8. Tracing application execution (this APK)

### Load path (verified)

1. `UserProfileViewModel` constructor calls `loadProfile()` (**direct**).
2. `loadProfile()` launches a coroutine (`BuildersKt.launch$default` +
   `UserProfileViewModel$loadProfile$1`) — **framework/coroutine indirection**.
3. Suspend lambda calls `loadUserProfile.invoke(continuation)` — **direct** on
   use-case field.
4. `LoadUserProfileUseCase.invoke` → `userProfileRepository.getProfile` —
   **direct** (interface invoke).
5. `UserProfileRepositoryImpl.getProfile` returns field `storedProfile` —
   **in-memory**, not disk/network (**direct** field read).

Wiring: `UserProfileRoute` builds `UserProfileViewModel.Factory` from
`HearingCompanionApp` → `AppContainer` use cases (**direct** in reconstructed
Route; Compose remember wrappers around UI callbacks).

### Save path (verified)

1. UI: `UserProfileScreen(…, onSave=…)` → `ProfileActionsRow` — Compose
   callback (**lambda**).
2. Route binds `onSave` to `viewModel::saveProfile` (Kotlin method reference →
   synthetic Function0 in JADX: `UserProfileRouteKt$UserProfileRoute$4$1`) —
   **lambda/callback**.
3. `saveProfile()` validates non-blank display name; launches
   `saveProfile$2` coroutine — **coroutine indirection**.
4. Coroutine calls `saveUserProfile.invoke(UserProfile, continuation)` —
   **direct**.
5. `SaveUserProfileUseCase.invoke` → `repository.saveProfile` — **direct**.
6. `UserProfileRepositoryImpl.saveProfile` assigns `storedProfile = profile`
   and returns it — **in-memory**.

Do **not** claim disk persistence from this APK: the impl is process memory only.

---

## 9. Following interfaces and implementations

`UserProfileRepository` is an interface (`bf` in Kotlin metadata). Only
`UserProfileRepositoryImpl` was located as the concrete type constructed in
`AppContainer`. Always confirm construction sites; do not assume a single
implementation without evidence.

---

## 10. Generated Compose / Kotlin code

Expect noise next to app logic:

- `ComposableSingletons$*`
- `UserProfileRouteKt$UserProfileRoute$N$1` lambdas
- `copy` bitmasks on data classes / UiState
- `$default` synthetic methods

Filter by package (`hearingcompanionlab`) and by `compiled from:` file names.

---

## 11. Obfuscation and decompiler limitations

This training APK is **not** minify/obfuscated (`isMinifyEnabled` false). Class
names are readable. JADX still:

- Emitted **exit status 3** (non-zero; not total failure when sources exist)
- Reported **225 tool error events** (`finished with errors, count: 225`)
- Post-hoc scan found **88 third-party source files** with `JADX ERROR` /
  `Method not decompiled` markers (**0** under `com.hearingcompanionlab`)
- These counts use **different units** and are **not** the same measurement;
  the CLI log has no per-event class list, so events cannot be fully attributed
  to files from saved evidence alone
- Produced WARN / broken inference inside some coroutine bodies
- Still recovered clear use-case and repository methods for this feature

When JADX is incomplete: open the same class in Smali (`apktool/smali_classes*`).

---

## 12. Comparing JADX with Smali (and Kotlin)

Selected method: `LoadUserProfileUseCase.invoke` → repository `getProfile`.

**Kotlin (source):**

```kotlin
suspend operator fun invoke(): UserProfile? = userProfileRepository.getProfile()
```

**JADX:**

```java
public final Object invoke(Continuation<? super UserProfile> continuation) {
    return this.userProfileRepository.getProfile(continuation);
}
```

**Smali (excerpt):**

```smali
iget-object v0, p0, L…/LoadUserProfileUseCase;->userProfileRepository:L…/UserProfileRepository;
invoke-interface {v0, p1}, L…/UserProfileRepository;->getProfile(Lkotlin/coroutines/Continuation;)Ljava/lang/Object;
```

| Detail | Kotlin | JADX | Smali |
|--------|--------|------|-------|
| Intent (delegate to repo) | clear | clear | clear |
| Suspend / Continuation | hidden | explicit | explicit |
| Register / invoke kind | n/a | n/a | `invoke-interface` |
| Nullability | `UserProfile?` | annotated / Object | signature annotation |

**When JADX is wrong:** trust Smali invokes and field accesses; use source only as
correlation when you own the app (as here). Never invent a call edge that Smali
does not show.

---

## 13. Interview exercises

1. From an APK alone, how do you decide whether profile data is stored on disk?
2. Why might `loadProfile` not appear as a direct caller of `getProfile` in a
   simple call graph?
3. What evidence separates shared KMP code from `androidApp` UI code in JADX?
4. JADX exits non-zero — when is the output still usable?
5. Name one hop in the save path that is a lambda rather than a direct invoke.

---

## Workbench commands

```bash
jadx --version
jadx-gui --version

.venv/bin/python scripts/python/srew_android/jadx_decompile.py \
  local/evidence/sha256/084de19b5c925b427db3d53b8aa29b83ae2baa2c9a2142ffcb2d5f84c0992d40
```

Case metadata: `cases/002-owned-android-static/metadata/jadx-decompile.json`.
