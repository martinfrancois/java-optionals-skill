# Changelog

## [1.1.0](https://github.com/martinfrancois/java-optionals-skill/compare/v1.0.4...v1.1.0) (2027-01-01)


### Features

* **scripts:** count replay grades that had a helper call ([52f11d3](https://github.com/martinfrancois/java-optionals-skill/commit/52f11d36f326f092afa945336ce0a488df60586f))
* **scripts:** replay a hosted run through the local judge ([72a3732](https://github.com/martinfrancois/java-optionals-skill/commit/72a37328d39b9a84f08bbae4171d000b1fb807ef))


### Bug Fixes

* **evals:** grade the sanitizer scenarios by listed defects ([8bbb2b8](https://github.com/martinfrancois/java-optionals-skill/commit/8bbb2b8fd67a8cc03de4140ae22677e36c0f4116)), refs [#188](https://github.com/martinfrancois/java-optionals-skill/issues/188)
* **evals:** list the deductions for focus and readability items ([1beeb30](https://github.com/martinfrancois/java-optionals-skill/commit/1beeb309b89b1b8cd6ec48628692393e33871f11))
* **scripts:** check the local solver revision before each run ([ba370fb](https://github.com/martinfrancois/java-optionals-skill/commit/ba370fb38d01c7f9eed71b67b25d967ecabec4d8)), refs [#183](https://github.com/martinfrancois/java-optionals-skill/issues/183)
* **scripts:** compile standalone Java submissions before grading ([4a94de2](https://github.com/martinfrancois/java-optionals-skill/commit/4a94de2e0d1c759dfe84ccfccd594138d5c151d5)), refs [#188](https://github.com/martinfrancois/java-optionals-skill/issues/188)
* **scripts:** harden eval suite staging and argument checks ([5f98692](https://github.com/martinfrancois/java-optionals-skill/commit/5f986927d85dc8ccf5b99c0301f40e4fb63299f7))
* **scripts:** match the local judge to hosted evaluations ([a6e2858](https://github.com/martinfrancois/java-optionals-skill/commit/a6e285819b8d14a52257c865f7035a263f169450)), refs [#183](https://github.com/martinfrancois/java-optionals-skill/issues/183)
* **scripts:** pick the replayed scenario from the suite the run names ([38710e7](https://github.com/martinfrancois/java-optionals-skill/commit/38710e70bdeb90e2403101a6117be3b59d5e073a))
* **scripts:** read the hosted judge from the run metadata ([8da2f12](https://github.com/martinfrancois/java-optionals-skill/commit/8da2f126711a13eb1df20c1095da3f611f0a2951)), refs [#183](https://github.com/martinfrancois/java-optionals-skill/issues/183)
* **scripts:** refuse symlinks in a reused replay output directory ([e90e77d](https://github.com/martinfrancois/java-optionals-skill/commit/e90e77d6a81c3fbe486a7e730f2b836fde8e039d))
* **scripts:** reject boolean scores and recognize slash invocations ([d55d446](https://github.com/martinfrancois/java-optionals-skill/commit/d55d446e868af1a4a0fc5408109c0f45ba10dc55))
* **scripts:** reject missing option values and invalid local screening counts ([#276](https://github.com/martinfrancois/java-optionals-skill/issues/276)) ([b15d43e](https://github.com/martinfrancois/java-optionals-skill/commit/b15d43e4c580d686dcc65c09f17b6fd857707760)), refs [#244](https://github.com/martinfrancois/java-optionals-skill/issues/244)
* **scripts:** report a failed main eval run on bash 3.2 ([9b3a597](https://github.com/martinfrancois/java-optionals-skill/commit/9b3a597108040273b2da87ddf1af44ed2aa99e67))
* **scripts:** resolve symlinks before .. in scenario paths ([f8a5aa0](https://github.com/martinfrancois/java-optionals-skill/commit/f8a5aa0a5769c527e8f92040344987758aa8648d))
* **scripts:** resolve the hosted judge per scored solution ([c3f6206](https://github.com/martinfrancois/java-optionals-skill/commit/c3f6206927642445c56c105e419abe2ab9fced01))
* **scripts:** resolve validator inputs independently of the caller directory ([0defcf3](https://github.com/martinfrancois/java-optionals-skill/commit/0defcf3c91979a90d99bcf41ead2d765d4ac546e))
* **scripts:** retire the previous grade right after the solver check ([aaea172](https://github.com/martinfrancois/java-optionals-skill/commit/aaea1727bc027f8175a6775b19da83b55cd97897))
* **scripts:** save a fetched replay report under its run ID ([ccbff6b](https://github.com/martinfrancois/java-optionals-skill/commit/ccbff6b17049e557f4327c6e80fcc52e33c1bed4))
* **scripts:** say that the local judge ignores a changed rubric context ([8efc178](https://github.com/martinfrancois/java-optionals-skill/commit/8efc178d84ffd6fbeb0aa9414bf2a41e3d8f37cb))
* **scripts:** skip grading failed and incomplete solver runs ([ca6dcbf](https://github.com/martinfrancois/java-optionals-skill/commit/ca6dcbfca1be07f716c5b8c570ec055ead65bc81)), refs [#183](https://github.com/martinfrancois/java-optionals-skill/issues/183)
* **scripts:** take the replay judge from the replayed solutions ([fd02982](https://github.com/martinfrancois/java-optionals-skill/commit/fd02982df33be6efee770907ee4b786c1ee6e0bb))
* **scripts:** validate local grades and match hosted percentages ([62cc4a8](https://github.com/martinfrancois/java-optionals-skill/commit/62cc4a886caf6df757c508b9ae663ffcd3ed5dac)), refs [#183](https://github.com/martinfrancois/java-optionals-skill/issues/183)

## [1.0.4](https://github.com/martinfrancois/java-optionals-skill/compare/v1.0.3...v1.0.4) (2026-11-08)


### Bug Fixes

* **skill:** state the presence-read rule once ([e58f067](https://github.com/martinfrancois/java-optionals-skill/commit/e58f0679509a4ff7e71631d1abf18a42a15d321b))

## [1.0.3](https://github.com/martinfrancois/java-optionals-skill/compare/v1.0.2...v1.0.3) (2026-11-02)


### Bug Fixes

* **evals:** let 09 read the target once without a named helper ([737a6e2](https://github.com/martinfrancois/java-optionals-skill/commit/737a6e27a24d7f5181259942ba5b646691118925))
* **evals:** name the file 52 and 53 must create ([89d7a66](https://github.com/martinfrancois/java-optionals-skill/commit/89d7a6608fe82fb64205ba7808cd587523f5fda1))
* **evals:** name the output file in seven prompts that named none ([0e59589](https://github.com/martinfrancois/java-optionals-skill/commit/0e5958912ee874cb9034c2af834fba96fc944ecd))

## [1.0.2](https://github.com/martinfrancois/java-optionals-skill/compare/v1.0.1...v1.0.2) (2026-10-21)


### Bug Fixes

* **evals:** bind the ScopedValue in 58 with call, which Java 25 has ([840ca32](https://github.com/martinfrancois/java-optionals-skill/commit/840ca329f65eb32e6ad30e34dc46319d98fdb87b))
* **evals:** follow the issues more closely after the code review ([dc542b3](https://github.com/martinfrancois/java-optionals-skill/commit/dc542b36bacc6f0404fe260fd5e5f1f295011619))
* **evals:** say which method the catalog binding item judges ([cb4d41c](https://github.com/martinfrancois/java-optionals-skill/commit/cb4d41cbaab0af83fe36d1586cab26331f7e0578))
* **scripts:** run the local solver in restricted mode ([fce13e5](https://github.com/martinfrancois/java-optionals-skill/commit/fce13e5db0e4b03a680da146048e7822f0aab9a6))
* **skill:** bind once, keep side effects plain, and pass the review gate ([657865b](https://github.com/martinfrancois/java-optionals-skill/commit/657865b124838b65c2872a7d25ff4d609e8435f9))
* **skill:** drop two phrases the review judge found said twice ([8fc0011](https://github.com/martinfrancois/java-optionals-skill/commit/8fc0011f42a7404695c3b52c969cc021cc2d4b63))
* **skill:** keep a present branch that also writes as a plain branch ([7784b07](https://github.com/martinfrancois/java-optionals-skill/commit/7784b0725877ac74c08e70fafa2702e49fe21058))
* **skill:** keep the examples out of the scenarios' domains ([dbba40d](https://github.com/martinfrancois/java-optionals-skill/commit/dbba40d0ee619c15ec13d87560274147d856d206))
* **skill:** state the helper rule once and the lazy-fallback rule once ([a3d9fce](https://github.com/martinfrancois/java-optionals-skill/commit/a3d9fce75bd490c2a0eefee1255a6470379f1dce))
* **skill:** stop naming the checked Carrier.call in the ScopedValue note ([1fb0be5](https://github.com/martinfrancois/java-optionals-skill/commit/1fb0be585558f09670007fcd23ec12a5b8d6bb06))

## [1.0.1](https://github.com/martinfrancois/java-optionals-skill/compare/v1.0.0...v1.0.1) (2026-10-02)


### Bug Fixes

* **renovate:** separate majors and automerge non-major updates ([94b92b5](https://github.com/martinfrancois/java-optionals-skill/commit/94b92b51703ee28f4f5e8b0eb8c05233372ceb3f))

## [1.0.0](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.28...v1.0.0) (2026-06-02)


### Miscellaneous Chores

* request 1.0.0 release ([f333834](https://github.com/martinfrancois/java-optionals-skill/commit/f333834c6f038ac55ac1cc44db5def85202b4e44))

## [0.1.28](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.27...v0.1.28) (2026-06-02)


### Bug Fixes

* structure optional skill references ([#59](https://github.com/martinfrancois/java-optionals-skill/issues/59)) ([9d8c602](https://github.com/martinfrancois/java-optionals-skill/commit/9d8c602e1bf54b4083087ab266981ab8203fcf9f))

## [0.1.27](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.26...v0.1.27) (2026-06-02)


### Bug Fixes

* improve optional skill review quality ([#57](https://github.com/martinfrancois/java-optionals-skill/issues/57)) ([8854855](https://github.com/martinfrancois/java-optionals-skill/commit/88548554a2e2df5fce59a802402376830dbbc393))

## [0.1.26](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.25...v0.1.26) (2026-06-02)


### Bug Fixes

* tighten optional skill disclosure ([#54](https://github.com/martinfrancois/java-optionals-skill/issues/54)) ([915235d](https://github.com/martinfrancois/java-optionals-skill/commit/915235d1b43f052d8bb3a59f4bf9d7e4df7c907b))

## [0.1.25](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.24...v0.1.25) (2026-06-01)


### Bug Fixes

* clarify checked-boundary optional guidance ([b8790c0](https://github.com/martinfrancois/java-optionals-skill/commit/b8790c038590b79adc922df566c05d0c835fe1ff))
* harden eval integrity and release safety ([09eb00d](https://github.com/martinfrancois/java-optionals-skill/commit/09eb00d4a39fe1b7831b59c6d4d3a4cac4d19466))
* harden release docs and validation ([4f5a95b](https://github.com/martinfrancois/java-optionals-skill/commit/4f5a95b90829f101878f028625ee72ebb7c74931))
* **skill:** block generic optional helper rewrites ([7426be4](https://github.com/martinfrancois/java-optionals-skill/commit/7426be4fafdf8145bd9b651a01e2c716de3eca78))
* **skill:** clarify checked-boundary optional cleanup ([0c13f57](https://github.com/martinfrancois/java-optionals-skill/commit/0c13f57e0fb98857873c1500bb93afc9b82d5793))
* **skill:** harden fake Optional iterable guidance ([04c476e](https://github.com/martinfrancois/java-optionals-skill/commit/04c476eab1b81ecffebd7a1c500b0dcda27e4736))
* support focused eval validation ([5db29a1](https://github.com/martinfrancois/java-optionals-skill/commit/5db29a1245b23d498976b25e2dfcaeb9679d97f9))

## [0.1.24](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.23...v0.1.24) (2026-05-31)


### Features

* **skill:** cover transcript-derived Optional patterns ([#49](https://github.com/martinfrancois/java-optionals-skill/issues/49)) ([112a314](https://github.com/martinfrancois/java-optionals-skill/commit/112a314ec85f2a5a85f3ac4bc59167a1017a3b7b))

## [0.1.23](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.22...v0.1.23) (2026-05-30)


### Bug Fixes

* **metadata:** clarify Tessl summary ([#47](https://github.com/martinfrancois/java-optionals-skill/issues/47)) ([d40378e](https://github.com/martinfrancois/java-optionals-skill/commit/d40378ef119da105c53a951a637f9f1c9289d867))
* **skill:** remove Vavr reference material ([#46](https://github.com/martinfrancois/java-optionals-skill/issues/46)) ([4d1ce97](https://github.com/martinfrancois/java-optionals-skill/commit/4d1ce974a287d24b60acaf4718da05b04ff106c1))

## [0.1.22](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.21...v0.1.22) (2026-05-30)


### Bug Fixes

* **skill:** clarify reference navigation ([f8c0c6c](https://github.com/martinfrancois/java-optionals-skill/commit/f8c0c6c7caa829123023e9aaffa9eea073763c02))

## [0.1.21](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.20...v0.1.21) (2026-05-30)


### Bug Fixes

* **skill:** improve review quality wording ([#40](https://github.com/martinfrancois/java-optionals-skill/issues/40)) ([d5b9312](https://github.com/martinfrancois/java-optionals-skill/commit/d5b9312b18fc35ff649ecc8d3f64af1e98ed6ba7))

## [0.1.20](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.19...v0.1.20) (2026-05-30)


### Bug Fixes

* **skill:** add validation checkpoint ([06bca63](https://github.com/martinfrancois/java-optionals-skill/commit/06bca63a64ca2df2f98e09cc530a478cb8fb21ac))

## [0.1.19](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.18...v0.1.19) (2026-05-30)


### Bug Fixes

* **skill:** clarify optional boundary rules ([f0e2b60](https://github.com/martinfrancois/java-optionals-skill/commit/f0e2b60c125bef904a3ff0a911bc821a8beb8de5))

## [0.1.18](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.17...v0.1.18) (2026-05-30)


### Bug Fixes

* **skill:** tighten reference guidance ([04f22e3](https://github.com/martinfrancois/java-optionals-skill/commit/04f22e3b523ebb4a2c035a8644a4df4a606cff07))

## [0.1.17](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.16...v0.1.17) (2026-05-30)


### Bug Fixes

* **skill:** shorten optional boundary rules ([24b2665](https://github.com/martinfrancois/java-optionals-skill/commit/24b26658aa7ea4dd8827eb94bbe7ce2fe5c82c00))

## [0.1.16](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.15...v0.1.16) (2026-05-30)


### Bug Fixes

* **skill:** compress lookup selector guidance ([ac2a1f6](https://github.com/martinfrancois/java-optionals-skill/commit/ac2a1f604efed0ec85f25c351c675d64c7f6a388))

## [0.1.15](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.14...v0.1.15) (2026-05-30)


### Bug Fixes

* **skill:** tighten optional workflow wording ([0b1328a](https://github.com/martinfrancois/java-optionals-skill/commit/0b1328a181b838c3ee4381e592e7cb06a8b88a69))

## [0.1.14](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.13...v0.1.14) (2026-05-30)


### Bug Fixes

* **skill:** preserve option-list lookups ([f8bd4bc](https://github.com/martinfrancois/java-optionals-skill/commit/f8bd4bcce1aa95899ddba106b4ca3babf30a22a3))

## [0.1.13](https://github.com/martinfrancois/java-optionals-skill/compare/v0.1.12...v0.1.13) (2026-05-30)


### Bug Fixes

* **skill:** tighten optional workflow guidance ([7660a5b](https://github.com/martinfrancois/java-optionals-skill/commit/7660a5b1c93d4a31689a530b605fde91e235ad16))

## 0.1.12 (2026-05-30)

- Published the Tessl tile with registry eval scenarios so the public Impact score is shown.

## 0.1.11 (2026-05-30)

- Initial public GitHub baseline for the Java Optional Skill for AI Agents.
