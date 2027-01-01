# Changelog

All notable changes to the Transcodely Python SDK will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Breaking changes are allowed on minor bumps until 1.0.0.

## [0.3.34](https://github.com/transcodely/transcodely-python/compare/v0.3.33...v0.3.34) (2027-01-01)


### Features

* add videos.get_multipart_upload to resume multipart uploads ([#116](https://github.com/transcodely/transcodely-python/issues/116)) ([976ab63](https://github.com/transcodely/transcodely-python/commit/976ab6317aaf67ffb4c9b371f432ea9013fc509c))

## [0.3.33](https://github.com/transcodely/transcodely-python/compare/v0.3.32...v0.3.33) (2026-12-25)


### Bug Fixes

* reconnect watch streams, typed errors, and idempotent retries ([#114](https://github.com/transcodely/transcodely-python/issues/114)) ([36cfff4](https://github.com/transcodely/transcodely-python/commit/36cfff46b8fe859690462bff9a135a58fb273d42))

## [0.3.32](https://github.com/transcodely/transcodely-python/compare/v0.3.31...v0.3.32) (2026-12-23)


### Features

* source fetch progress on jobs ([#112](https://github.com/transcodely/transcodely-python/issues/112)) ([c03ff64](https://github.com/transcodely/transcodely-python/commit/c03ff64309f00ae79ff16f6ea63f5c3893d7ae39))


### Documentation

* clarify source fetch progress comments ([#113](https://github.com/transcodely/transcodely-python/issues/113)) ([629b938](https://github.com/transcodely/transcodely-python/commit/629b93832b3d3cb5478e3e6007403af3d2ea6c81))
* sync proto comments for multipart upload size limit ([#111](https://github.com/transcodely/transcodely-python/issues/111)) ([d3382bf](https://github.com/transcodely/transcodely-python/commit/d3382bfb812d19731778f1adaf1dad2ebbcefa8c))
* sync proto comments for output download url and webhook api_version ([#109](https://github.com/transcodely/transcodely-python/issues/109)) ([682f304](https://github.com/transcodely/transcodely-python/commit/682f3042f22d418f40ca1b3e0da9b4964492aef2))

## [0.3.31](https://github.com/transcodely/transcodely-python/compare/v0.3.30...v0.3.31) (2026-12-10)


### Features

* upload without processing, output download urls and video expiry (#) ([1d81e5f](https://github.com/transcodely/transcodely-python/commit/1d81e5f135330ff97aa3b63af2c4e22e2ed17e09))

## [0.3.30](https://github.com/transcodely/transcodely-python/compare/v0.3.29...v0.3.30) (2026-12-08)


### Features

* sync api 5.55 (viewer ticket on private videos) ([#104](https://github.com/transcodely/transcodely-python/issues/104)) ([3712f22](https://github.com/transcodely/transcodely-python/commit/3712f22d28fd09f9057647806f782b1278cab4ae))

## [0.3.29](https://github.com/transcodely/transcodely-python/compare/v0.3.28...v0.3.29) (2026-12-04)


### Features

* sync api 5.54 (source download, playback series, list filters) ([#102](https://github.com/transcodely/transcodely-python/issues/102)) ([3c3c397](https://github.com/transcodely/transcodely-python/commit/3c3c39767aab46018acd844aa1558e69f5b82aaa))

## [0.3.28](https://github.com/transcodely/transcodely-python/compare/v0.3.27...v0.3.28) (2026-12-03)


### Features

* list filters and cursors, typed idempotent replay errors, no presigned urls in errors ([#100](https://github.com/transcodely/transcodely-python/issues/100)) ([246a680](https://github.com/transcodely/transcodely-python/commit/246a680697c2daa930a5f611113d34eacecc3a60))

## [0.3.27](https://github.com/transcodely/transcodely-python/compare/v0.3.26...v0.3.27) (2026-12-03)


### Features

* add uploads.put_file and videos.wait_until_ready ([#95](https://github.com/transcodely/transcodely-python/issues/95)) ([86b97c3](https://github.com/transcodely/transcodely-python/commit/86b97c3fe05344a6f251196311949d3d9ccd09b0))

## [0.3.26](https://github.com/transcodely/transcodely-python/compare/v0.3.25...v0.3.26) (2026-11-29)


### Features

* playback signing keys, viewer progress and api 5.52 additions ([#93](https://github.com/transcodely/transcodely-python/issues/93)) ([2bc4b04](https://github.com/transcodely/transcodely-python/commit/2bc4b0410552a130e1c3594f56585cdc6e59bcfd))

## [0.3.25](https://github.com/transcodely/transcodely-python/compare/v0.3.24...v0.3.25) (2026-11-28)


### Features

* imports, caption file upload and correct handling of limit refusals ([#91](https://github.com/transcodely/transcodely-python/issues/91)) ([23f07d4](https://github.com/transcodely/transcodely-python/commit/23f07d46ec83514f45d027863e42f200d2f49102))

## [0.3.24](https://github.com/transcodely/transcodely-python/compare/v0.3.23...v0.3.24) (2026-11-23)


### Features

* delivery regions on hosting config and per-region delivery usage ([#89](https://github.com/transcodely/transcodely-python/issues/89)) ([559c0fb](https://github.com/transcodely/transcodely-python/commit/559c0fbe1580653964dd6bea6cb7d65f74811966))

## [0.3.23](https://github.com/transcodely/transcodely-python/compare/v0.3.22...v0.3.23) (2026-11-15)


### Features

* sync protos for api 5.47.0 (translation minimum, AI pricing docs) ([6fd1555](https://github.com/transcodely/transcodely-python/commit/6fd1555bae63ed2029152e2b71370ab88e7f5a29))
* sync protos for api 5.47.0 (translation minimum, AI pricing docs) ([f22b447](https://github.com/transcodely/transcodely-python/commit/f22b447aa94cc2cfb53bb32c8d0abf9dc13a0cd7))

## [0.3.22](https://github.com/transcodely/transcodely-python/compare/v0.3.21...v0.3.22) (2026-11-09)


### Features

* free captions trial (GetFreeTrial) ([ffcad73](https://github.com/transcodely/transcodely-python/commit/ffcad73547e3e34af74ebb5f3ef475141f283ec7))
* free captions trial and videos.get_free_trial ([cea2184](https://github.com/transcodely/transcodely-python/commit/cea21846cfe953858c2aa0844a2d32779c704509))

## [0.3.21](https://github.com/transcodely/transcodely-python/compare/v0.3.20...v0.3.21) (2026-11-08)


### Features

* caption style variants (SetDefaultCaptionStyle, DeleteCaptionStyle) ([478bc9d](https://github.com/transcodely/transcodely-python/commit/478bc9d9ba30dfbca27287c03daa7fc29d00a667))
* caption style variants and videos.set_default_caption_style / delete_caption_style ([dda0bad](https://github.com/transcodely/transcodely-python/commit/dda0badeeb05dca4951184db5c53abe8ebccc7c6))

## [0.3.20](https://github.com/transcodely/transcodely-python/compare/v0.3.19...v0.3.20) (2026-11-08)


### Features

* caption cue styles and RestyleCaptions ([ab974a5](https://github.com/transcodely/transcodely-python/commit/ab974a5a31d6c7bfd3f8741982603655fdabbaf4))
* caption cue styles and videos.restyle_captions ([dde1f70](https://github.com/transcodely/transcodely-python/commit/dde1f70c0d35300f89f69aa832f026f82b1d1cee))

## [0.3.19](https://github.com/transcodely/transcodely-python/compare/v0.3.18...v0.3.19) (2026-11-07)


### Features

* protos for api 5.38.0 (guide page, caption glossary, caption translation contract) ([bde52f1](https://github.com/transcodely/transcodely-python/commit/bde52f1d78f84d0cf7e811e20bf7ba5566970a85))
* resync protos for api 5.38.0 — guide page, caption translation, glossary ([cf0c197](https://github.com/transcodely/transcodely-python/commit/cf0c197f017a7a1bbaf76df5e2b05e0fc69979ae))


### Bug Fixes

* **errors:** classify failed_precondition as PreconditionError ([edc86f5](https://github.com/transcodely/transcodely-python/commit/edc86f5e32744e20ab64023b8f2b9e0f4f69cb55))
* **errors:** classify failed_precondition as PreconditionError ([8619245](https://github.com/transcodely/transcodely-python/commit/8619245e63a9391829f3fda76c2284abd19c5bbe)), closes [#52](https://github.com/transcodely/transcodely-python/issues/52)
* **proto:** sync protos from api 3137f067 (label pattern, insights correction docs, highlights billing) ([99f26fb](https://github.com/transcodely/transcodely-python/commit/99f26fbc282670b1ba06c8d47a75cea804d2fa0e))
* **proto:** sync protos from api 3137f067 (label pattern, insights correction docs, highlights billing) ([1ab288f](https://github.com/transcodely/transcodely-python/commit/1ab288fd8b1811b055c6f0d6cb33c0495f2c6d64))

## [0.3.18](https://github.com/transcodely/transcodely-python/compare/v0.3.17...v0.3.18) (2026-11-02)


### Features

* resync protos for source retention (api v5.33.0) ([9ebefb1](https://github.com/transcodely/transcodely-python/commit/9ebefb1ac0bf12a873701d9053b76662ebfb60bd))
* source retention — source_pinned at creation, Video.source_expires_at, retained-source usage ([aac8e33](https://github.com/transcodely/transcodely-python/commit/aac8e33b4fa34b5698f71b6716f2f0818c36af48))

## [0.3.17](https://github.com/transcodely/transcodely-python/compare/v0.3.16...v0.3.17) (2026-10-31)


### Features

* highlight clips — videos.generate_highlights, VideoHighlight, two webhook events ([3b49d18](https://github.com/transcodely/transcodely-python/commit/3b49d18794f226b79a941e7ef2a8e5d577197038))
* resync protos for highlights (api v5.31.0) ([e7a5614](https://github.com/transcodely/transcodely-python/commit/e7a5614f635225379f8158f2ec6cbbb32916c7ed))

## [0.3.16](https://github.com/transcodely/transcodely-python/compare/v0.3.15...v0.3.16) (2026-10-31)


### Features

* resync protos — auto_abr accepted, tone-mapping refusal rule, validation error envelope ([20e5236](https://github.com/transcodely/transcodely-python/commit/20e5236efe1e9d48d662b04d11035641c2b9fa6d))
* resync protos — auto_abr accepted, tone-mapping refusal rule, validation error envelope ([27bd4fa](https://github.com/transcodely/transcodely-python/commit/27bd4fa4d9a3ecdb121086cb60076cce8d25bb54))


### Bug Fixes

* read the ErrorDetails detail by type and degrade cleanly without one ([0c1cafb](https://github.com/transcodely/transcodely-python/commit/0c1cafb7e22e2be6aaf35567e327e77473b425d3))


### Documentation

* describe the validation error envelope and pin it with a test ([a5dc2f6](https://github.com/transcodely/transcodely-python/commit/a5dc2f69a8ef767c7876e17e8a3c1c1c2c6f35b4))

## [0.3.15](https://github.com/transcodely/transcodely-python/compare/v0.3.14...v0.3.15) (2026-10-30)


### Features

* resync protos to api master — usage hosting_estimated_from, encoding_mode echo ([97a81ce](https://github.com/transcodely/transcodely-python/commit/97a81cece6ecfc92347740819a96c51a446064bf))

## [0.3.14](https://github.com/transcodely/transcodely-python/compare/v0.3.13...v0.3.14) (2026-10-27)


### Features

* rate cards — GetPricing (your effective prices) and resynced protos ([df01665](https://github.com/transcodely/transcodely-python/commit/df01665703f013d7a91beaf8d54bd06752be2e4c))
* sync protos for rate cards; add getPricing ([40eaf3c](https://github.com/transcodely/transcodely-python/commit/40eaf3c619fcb2f10c8e3e20228d60474f90cf66))

## [0.3.13](https://github.com/transcodely/transcodely-python/compare/v0.3.12...v0.3.13) (2026-10-26)


### Features

* generate_insights from existing captions (api 5.26.0) ([#65](https://github.com/transcodely/transcodely-python/issues/65)) ([7f9b5a4](https://github.com/transcodely/transcodely-python/commit/7f9b5a4bd97afa54ee5ccb89d1d7b0952a4c7ed0))

## [0.3.12](https://github.com/transcodely/transcodely-python/compare/v0.3.11...v0.3.12) (2026-10-25)


### Features

* auto_insights upload option (api 5.25.0) ([#63](https://github.com/transcodely/transcodely-python/issues/63)) ([9ac0f65](https://github.com/transcodely/transcodely-python/commit/9ac0f65bf6019c2552742ea0f8d002972354f5eb))

## [0.3.11](https://github.com/transcodely/transcodely-python/compare/v0.3.10...v0.3.11) (2026-10-25)


### Features

* transcripts & insights surface (proto sync) ([#61](https://github.com/transcodely/transcodely-python/issues/61)) ([ad8123e](https://github.com/transcodely/transcodely-python/commit/ad8123e1e5172a492524b3484706a93b7e8d79d2))

## [0.3.10](https://github.com/transcodely/transcodely-python/compare/v0.3.9...v0.3.10) (2026-09-22)


### Features

* **proto:** per-title search curve — seed_crf, met_target, probes (api 5.23.0) ([#59](https://github.com/transcodely/transcodely-python/issues/59)) ([bfeb995](https://github.com/transcodely/transcodely-python/commit/bfeb995554cb99231de9da67a22bffdcefede163))

## [0.3.9](https://github.com/transcodely/transcodely-python/compare/v0.3.8...v0.3.9) (2026-09-15)


### Features

* **proto:** sync content-analysis report (per-title) ([#57](https://github.com/transcodely/transcodely-python/issues/57)) ([122b950](https://github.com/transcodely/transcodely-python/commit/122b950ff551f5930ea6771dc008a2454bb9410e))
* **proto:** sync IngestRuleService (ingest rules) ([#56](https://github.com/transcodely/transcodely-python/issues/56)) ([fe21ca4](https://github.com/transcodely/transcodely-python/commit/fe21ca4ac91564cc492e26523a32d60e5865b7f3))
* **proto:** sync OutputReport (job output facts + verdict) ([#54](https://github.com/transcodely/transcodely-python/issues/54)) ([088c6d1](https://github.com/transcodely/transcodely-python/commit/088c6d1c7c638b70375e017aeeaadc94a47052d4))
* **proto:** sync protos to api 5.21.0 — optional app_id, per-title accepted, rule clear flags ([#58](https://github.com/transcodely/transcodely-python/issues/58)) ([410919c](https://github.com/transcodely/transcodely-python/commit/410919c4ee19e17761bbacf5f4ec9beefcc4f289))

## [0.3.8](https://github.com/transcodely/transcodely-python/compare/v0.3.7...v0.3.8) (2026-08-16)


### Features

* **billing:** budget, outstanding balance and mid-cycle settlement ([#49](https://github.com/transcodely/transcodely-python/issues/49)) ([ca106d6](https://github.com/transcodely/transcodely-python/commit/ca106d6179ec60dd6cdbc58aa22d08903c35fe4c))
* sync protos from api 5.5.0 — player config + caption styling ([#46](https://github.com/transcodely/transcodely-python/issues/46)) ([5aa0e83](https://github.com/transcodely/transcodely-python/commit/5aa0e837744d028449f96509254206b6a5a19cc1))

## [0.3.7](https://github.com/transcodely/transcodely-python/compare/v0.3.6...v0.3.7) (2026-08-11)


### Features

* billing profile + portal sessions from api 4.13.0 ([#42](https://github.com/transcodely/transcodely-python/issues/42)) ([bbed840](https://github.com/transcodely/transcodely-python/commit/bbed8404df06c2d2d2e015dc51099361de44e1a7))
* billing standing from api 4.15.0 ([#44](https://github.com/transcodely/transcodely-python/issues/44)) ([4ee7cce](https://github.com/transcodely/transcodely-python/commit/4ee7cceeb66ebd434c5ab5dd63cd7bfec8131d71))

## [0.3.6](https://github.com/transcodely/transcodely-python/compare/v0.3.5...v0.3.6) (2026-08-08)


### Features

* job cost breakdown + video_id from api 4.9.0 ([#39](https://github.com/transcodely/transcodely-python/issues/39)) ([b35ea94](https://github.com/transcodely/transcodely-python/commit/b35ea94d517286aa64834a1eadccdaa34470fa60))

## [0.3.5](https://github.com/transcodely/transcodely-python/compare/v0.3.4...v0.3.5) (2026-08-02)


### Features

* **client:** auto_captions on video uploads + captions_cost on Video ([a796236](https://github.com/transcodely/transcodely-python/commit/a796236123e7545b37d96211afaa78ac590f05ba))

## [0.3.4](https://github.com/transcodely/transcodely-python/compare/v0.3.3...v0.3.4) (2026-08-02)


### Features

* **client:** animated preview fps up to 30 + mp4-only format ([06f47a3](https://github.com/transcodely/transcodely-python/commit/06f47a30a0774dd6ec648feaa8b3f3b96c2bbfe0))

## [0.3.3](https://github.com/transcodely/transcodely-python/compare/v0.3.2...v0.3.3) (2026-08-02)


### Features

* **client:** surface signed CDN asset URLs on job reads ([d585023](https://github.com/transcodely/transcodely-python/commit/d5850237df56416922e8d692f80bb9c55a7c8c58))

## [0.3.2](https://github.com/transcodely/transcodely-python/compare/v0.3.1...v0.3.2) (2026-07-29)


### Features

* expose daily usage buckets and webhook endpoint health + event object-id filtering ([#23](https://github.com/transcodely/transcodely-python/issues/23)) ([e24bdd0](https://github.com/transcodely/transcodely-python/commit/e24bdd0cd2e6037d8e3ab80b536ea114f6e94cbf))
* post-launch feature program integration (transcodely-python) ([#31](https://github.com/transcodely/transcodely-python/issues/31)) ([c498665](https://github.com/transcodely/transcodely-python/commit/c498665f5bb379186d9e7fd5374111371ed22099))
* sync protos — video.ready/video.failed events, CreateFromUrl, clear_tags ([#25](https://github.com/transcodely/transcodely-python/issues/25)) ([e63d37b](https://github.com/transcodely/transcodely-python/commit/e63d37bf39dd7a59ea03b8780535aed6366aa103))
* sync protos with api 3.10 — billing, admin observability, captions text tracks ([#32](https://github.com/transcodely/transcodely-python/issues/32)) ([a7645fc](https://github.com/transcodely/transcodely-python/commit/a7645fcdfe20791f5ae7b4645c2a96a3eb80d6e7))
* sync VideoService analytics RPCs (GetStats, ListTopVideos) ([#26](https://github.com/transcodely/transcodely-python/issues/26)) ([20fa045](https://github.com/transcodely/transcodely-python/commit/20fa04545a9fbe2c211ff5b08615b343c55c0da3))


### Bug Fixes

* **jobs:** add managed kwarg, fix quickstart examples, resync webhook vectors ([#21](https://github.com/transcodely/transcodely-python/issues/21)) ([5183bf0](https://github.com/transcodely/transcodely-python/commit/5183bf067bb6b0269a4830944f8be93dbfdfa814)), closes [#17](https://github.com/transcodely/transcodely-python/issues/17)


### Documentation

* note content-aware encoding is rejected at create ([#27](https://github.com/transcodely/transcodely-python/issues/27)) ([14e6f7c](https://github.com/transcodely/transcodely-python/commit/14e6f7c0c02af3df954c34388b070b452186c35e))

## [0.3.1](https://github.com/transcodely/transcodely-python/compare/v0.3.0...v0.3.1) (2026-07-15)


### Features

* **resources:** match the documented public surface ([#19](https://github.com/transcodely/transcodely-python/issues/19)) ([4eb4110](https://github.com/transcodely/transcodely-python/commit/4eb411056b78742d92dc5a7c78478ff0812f7aee))

## [0.3.0](https://github.com/transcodely/transcodely-python/compare/v0.2.0...v0.3.0) (2026-07-15)


### ⚠ BREAKING CHANGES

* App.webhook, CreateAppRequest.webhook, and UpdateAppRequest.webhook (WebhookConfig / CreateWebhookConfig / UpdateWebhookConfig) are removed; the proto field numbers/names are now reserved. App-level webhook configuration is superseded by the WebhookService endpoints API, already exposed in this SDK as client.webhook_endpoints (create / retrieve / update / delete / list / rotate_secret / send_test / list_deliveries / get_health) with signature-verification helpers under client.webhooks. The three removed types are dropped from transcodely.types imports and __all__.

### Features

* sync protos — explicit app scoping; remove legacy app webhook config ([#15](https://github.com/transcodely/transcodely-python/issues/15)) ([9784930](https://github.com/transcodely/transcodely-python/commit/9784930122a899fa60469b687c51d85d7ac987bc))

## [0.2.0](https://github.com/transcodely/transcodely-python/compare/v0.1.3...v0.2.0) (2026-07-12)


### ⚠ BREAKING CHANGES

* `Event.livemode` is removed and API keys no longer carry an environment (no `ak_test_`/`ak_live_` distinction).

### Features

* proto resync — rotation metadata + measured output metrics ([#11](https://github.com/transcodely/transcodely-python/issues/11)) ([e5fa0e8](https://github.com/transcodely/transcodely-python/commit/e5fa0e8d85adabd296cb362cd6d419c1bb735e48))
* remove API-key environment and webhook livemode ([#13](https://github.com/transcodely/transcodely-python/issues/13)) ([0b68641](https://github.com/transcodely/transcodely-python/commit/0b68641fc7508c55114eae78ec9d99269ef91312))
* **webhooks:** add signature verification and endpoint/event resources ([#10](https://github.com/transcodely/transcodely-python/issues/10)) ([e742828](https://github.com/transcodely/transcodely-python/commit/e742828d6ce91ec8cc16d82ee6bc1982a5787a94))


### Documentation

* commit CLAUDE.md (was untracked — the routine fleet reads it via the GitHub API) ([b2a843e](https://github.com/transcodely/transcodely-python/commit/b2a843e64e3589f3adbbb86fc1c4a5b5ef85cfda))

## [0.1.3](https://github.com/transcodely/transcodely-python/compare/v0.1.2...v0.1.3) (2026-07-07)


### Documentation

* **examples:** add S3-compatible (custom-endpoint) origin example ([#7](https://github.com/transcodely/transcodely-python/issues/7)) ([bfc1ee5](https://github.com/transcodely/transcodely-python/commit/bfc1ee5dfd6ac1803b9e94f4aaf3ada71421724a))

## [0.1.2](https://github.com/transcodely/transcodely-python/compare/v0.1.1...v0.1.2) (2026-07-02)


### Features

* **origins:** add Cloudflare R2 as a first-class provider ([#4](https://github.com/transcodely/transcodely-python/issues/4)) ([d01c2af](https://github.com/transcodely/transcodely-python/commit/d01c2af2e0cafa32e4cb68213bebaf00eaa65c2f))
* sync proto — thumbnail path_template + accumulated drift ([#5](https://github.com/transcodely/transcodely-python/issues/5)) ([cffc367](https://github.com/transcodely/transcodely-python/commit/cffc367524ba4bda374be8f528e20533cf2b040c))

## [0.1.1](https://github.com/transcodely/transcodely-python/compare/v0.1.0...v0.1.1) (2026-05-05)


### Features

* initial 0.1.0 alpha release ([25da9b2](https://github.com/transcodely/transcodely-python/commit/25da9b2cdbf46ee6225babbacb5a5616a50d6070))

## [0.1.0] — Alpha

Initial public alpha. Sync-only client; async support is planned for a later release. Covers 100% of the public RPC surface (56 RPCs across 10 services). Stripe-style facade: lazy resource namespaces, auto-pagination via `auto_paging_iter()`, auto-idempotency on `create` mutations, typed exception hierarchy (1 base + 8 concrete), Watch streams with auto-reconnect, calendar-versioned API.
