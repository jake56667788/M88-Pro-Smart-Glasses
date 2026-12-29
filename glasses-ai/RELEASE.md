# Glasses-ai APK Release Reference

This folder documents the release asset currently hosted in [`jake56667788/Glasses-ai`](https://github.com/jake56667788/Glasses-ai), which otherwise contains only a 13-byte `README.md` (`# Glasses-ai`).

> **Note:** `wheat.pro-2.0.20-gp-split-apks.zip` is the **companion/official APK for the glasses themselves**—it is **not** custom software built or developed in this repository.

## Release Asset (`Beta`)

- **Release page:** https://github.com/jake56667788/Glasses-ai/releases/tag/Beta
- **Tag:** `Beta`
- **Published:** 2026-12-27T04:38:03Z
- **Asset filename:** `wheat.pro-2.0.20-gp-split-apks.zip`
- **Direct download:** https://github.com/jake56667788/Glasses-ai/releases/download/Beta/wheat.pro-2.0.20-gp-split-apks.zip
- **Size:** 154,849,323 bytes (~147.7 MB)
- **Content type:** `application/zip`
- **SHA-256:** `a3701d18bdb6b0557c313b33ba61320450c8673e41ae8a8300bf32f1849cd0a6`
- **Download count at inspection:** 9

## Migrating the APK Binary

Because the zip is ~147.7 MB (above GitHub's 100 MB per-file Git limit), it must be stored as a **GitHub Release asset** rather than committed directly to this repository.

To finish moving it off `Glasses-ai`:
1. Download `wheat.pro-2.0.20-gp-split-apks.zip` from the link above.
2. Create a new Release in `jake56667788/M88-Pro-Smart-Glasses` (e.g., tag `Beta` or `v2.0.20`) and attach the zip as a release asset.
3. Verify the uploaded asset's SHA-256 matches `a3701d18bdb6b0557c313b33ba61320450c8673e41ae8a8300bf32f1849cd0a6`.
4. Only after verifying the new release asset should `jake56667788/Glasses-ai` be deleted (deleting it earlier will break the download link and lose the file).
