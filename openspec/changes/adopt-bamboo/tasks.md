# Tasks

## 1. Package foundation

- [x] 1.1 Complete [B01](bamboo/B01-package.md); verify inert and pre-project loading, nested consumers, relocated paths, checksum rejection, and the standalone CTest listing on the approved toolchains.
- [x] 1.2 Complete [B02.1](bamboo/B02-features.md#b021-registry-and-declarations); verify feature declarations register metadata without applying features and reject malformed declarations.
- [x] 1.3 Complete [B02.2](bamboo/B02-features.md#b022-conflict-declarations); verify unknown, duplicate, self, and asymmetric conflict declarations fail during package loading.
- [x] 1.4 Complete [B02.3](bamboo/B02-features.md#b023-project-and-target-state); verify project and target state stays isolated across directories and configure runs.
- [x] 1.5 Complete [B02.4](bamboo/B02-features.md#b024-public-registration-and-ownership); verify public calls, registration limits, supported types, and target ownership checks.
- [x] 1.6 Complete [B02.5](bamboo/B02-features.md#b025-effective-feature-selection); verify defaults, additions, exclusions, inheritance, and type compatibility resolve as specified.
- [x] 1.7 Complete [B02.6](bamboo/B02-features.md#b026-validation-and-application); verify all selected features validate before any apply callback and then apply in registration order.
- [x] 1.8 Complete [B02.7](bamboo/B02-features.md#b027-finalization-and-integration); verify each participating project finalizes once and the assembled package passes consumer checks.
- [x] 1.9 Complete [B03](bamboo/B03-ci.md); verify each CI job uses its intended compiler, both NVCC jobs build the mixed-language smoke target, and CPU jobs need no CUDA.
- [x] 1.10 Complete [B04](bamboo/B04-setup.md); configure, build, and rebuild C++ and mixed CUDA targets from plain shells while preserving explicit compiler selection and Linux behavior.

**B03 CI evidence (2027-01-02).** GitHub Actions run 53300773578 at commit dcece5e passed all six jobs. CPU suites passed 53/53 cases; each CUDA suite passed the mixed smoke case. CMake/CTest were 4.5.2 in five jobs and 3.31.12 in the Linux GCC compatibility job; Ninja was 1.13.2. C++ identities were GNU, Clang, and MSVC 19.52.37032. NVCC was 13.5.79 with CUDA Toolkit 13.5.1 (Linux APT package 13.5.1-1). The mixed target compiled and linked for architecture 89 with static CUDA Runtime and did not execute its kernel. Physical-GPU native evidence remains unavailable locally.

**B04 local evidence (2027-01-02).** Windows x64, CMake/CTest 4.4.2, Ninja 1.13.2 and MSVC 19.51.36260.0. All six Windows CPU setup cases passed, including package-load inertness, plain-PowerShell configure/build/reconfigure/clean rebuild/no-op, refreshed environment use by a separate process, explicit MSVC and GNU compilers, `CC`/`CXX`, toolchain and launcher preservation, nested setup calls and isolated missing-MSVC failure. The Windows CUDA setup case passed with NVCC 13.4.92 and verified cross-file device linking plus final executable linking without running a kernel. The unit test covers Linux and non-Ninja no-op behavior; the live Linux preset remains in the CI matrix. Local WSL was unavailable because the WSL service denied distro enumeration.

**B05 local evidence (2027-01-02).** Windows x64, CMake/CTest 4.4.2 and MSVC 19.51.36260.0: the full Windows CPU preset passed 61/61 cases and the Windows CUDA preset passed 3/3 cases. The new CPU option-routing and warning cases also passed with MSYS2 GCC 16.1.0 and Clang 22.1.8 (2/2 each). Local NVCC 13.4.92/MSVC compiled the mixed routing fixture, forwarded the matching host selector via `-Xcompiler`, reported NVCC #20198-D and MSVC C4100 at their originating stages, escalated both, and built the corrected control. Evidence is written under `build/windows-msvc-cuda/work/integration.warnings.cuda/compiler-options-evidence.txt`. B05 remains open until the required CUDA Toolkit 13.5.1 cases pass on both B03 CUDA CI runners.

## 2. Project checks

- [ ] 2.1 Complete [B05](bamboo/B05-compiler-options.md); inspect C++ and CUDA option routing and verify independent warning escalation on selected targets.
- [ ] 2.2 Complete [B06](bamboo/B06-cache-visibility.md); compare basic and advanced cache listings across reconfiguration and verify user values persist.
- [ ] 2.3 Complete [B07](bamboo/B07-format-checks.md); verify aggregate isolation, late source discovery, controlled format failure, and the production missing-tool diagnostic through CTest.
- [ ] 2.4 Complete [B08](bamboo/B08-text-checks.md); exercise every text rule, ignored and binary exclusions, nested ownership, and non-mutating failures in a temporary worktree.
- [ ] 2.5 Complete [B09](bamboo/B09-public-headers.md); verify compiled and header-only libraries, default builds, isolated aggregates, missing includes, and private dependency leaks.
- [ ] 2.6 Complete [B10](bamboo/B10-compile-commands.md); verify database links and copies, disabled and nested consumers, and switching presets.
- [ ] 2.7 Complete [B11](bamboo/B11-cxx-analysis.md); verify each analyzer mode, generated inputs, partial rebuilds, and real parallel analyzer work.
- [ ] 2.8 Complete [B12](bamboo/B12-cuda-analysis.md); verify independent host/device diagnostics and CUDA-only analysis on both platforms without requiring a GPU.

## 3. Compilation and diagnostics

- [ ] 3.1 Complete [B13](bamboo/B13-cuda-properties-ipo.md); inspect compile and device-link commands and verify library/executable placement, both runtime linkages, separable compilation, and IPO.
- [ ] 3.2 Complete [B14](bamboo/B14-unity-pch.md); verify all Unity/PCH combinations, project isolation, mixed-language checks, analyzer conflicts, and public-header checks.
- [ ] 3.3 Complete [B15](bamboo/B15-sanitizers.md); verify supported and rejected combinations, runtime propagation through static libraries, and controlled executable failures on the required platforms.
- [ ] 3.4 Complete [B16](bamboo/B16-stl-hardening.md); verify Release, PCH, and sanitizer combinations and confirm unsupported configurations fail without changing external targets.
- [ ] 3.5 Complete [B17](bamboo/B17-compute-sanitizer.md); verify CTest labels without hardware and record separate local GPU results for clean, failing, and isolated retry cases.
- [ ] 3.6 Complete [B18](bamboo/B18-ccache.md); observe a real cache hit and header invalidation and verify defaults, exclusions, launcher order, MSVC, and NVCC.
- [ ] 3.7 Complete [B19](bamboo/B19-build-profiling.md); compare Ninja and CMake builds, preserve reports on no-op builds, and reject unsupported CMake only when selected.

## 4. Generated files and adoption evidence

- [ ] 4.1 Complete [B20](bamboo/B20-configuration-headers.md); verify output paths, visibility, extra dependencies, collision rejection, and stable timestamps.
- [ ] 4.2 Complete [B21](bamboo/B21-embedded-resources.md); verify exact bytes, named access, collisions, deterministic enumeration, and recompilation of only the generated source.
- [ ] 4.3 Complete [B22](bamboo/B22-build-git-metadata.md); verify missing Git, nested repositories, source archives, and clean/dirty transitions without treating query failures as clean.
- [ ] 4.4 Complete [B23](bamboo/B23-ide-organization.md); verify nested paths, existing folders, shared files, generated headers, and documented generator limitations.
- [ ] 4.5 Complete [B24](bamboo/B24-configuration-summary.md); verify caller isolation, tool versions, overrides, and no output or version probes without an explicit request.
- [ ] 4.6 Complete [B25](bamboo/B25-adoption.md) for one exact revision; run standalone and published-package consumer checks, review registered features and deferred capabilities, verify the MIT license in the archive, and submit evidence for owner review.

## Workflow follow-up

- Consumer migrations remain in the Panda and Drip repositories and require their own approved changes.
- Keep the Bamboo release gate separate from B25 qualification; do not publish from this plan alone.
