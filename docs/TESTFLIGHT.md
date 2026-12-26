# TestFlight build and upload

App Store Connect app: **ObjectScanner by Rutherford** (`6852465558`).
Bundle ID: `com.rutherfordgit.objectscanner`; Apple team: `69X3GGKZBQ`.
The on-device name remains ObjectScanner.

## Build

The **Build TestFlight IPA** GitHub Actions workflow uses macOS 26 / Xcode 26.6
and checksum-verified asc 7.14.0. It runs on relevant main pushes or manual
dispatch. It archives and exports an App Store-signed IPA, verifies its code
signature, embedded provisioning, version, and bundled upstream notices, then
saves the IPA with build evidence for seven days.

Version is `0.1`; build numbers are `<GitHub run number>.<attempt>`, so reruns
get distinct build numbers. Before resetting workflow history or migrating
repositories, compare Apple's latest build number and adjust this scheme.

Repository Actions secrets:
- `APPLE_DISTRIBUTION_P12_BASE64`: base64-encoded distribution signing identity.
- `APPLE_DISTRIBUTION_P12_PASSWORD`: its PKCS#12 password.
- `OBJECTSCANNER_PROFILE_BASE64`: base64-encoded App Store provisioning profile.

Signing assets are only decoded into owner-only temporary files and used in
an isolated keychain via `asc signing run`. Never commit private keys, profiles,
API keys, passwords, or decoded signing inputs. Rotate the profile/certificate
before their expiration in December 2027.

## Upload

The workflow intentionally does **not** store an Apple API administrative key.
From an authenticated machine with asc installed, download the run's
`ObjectScanner-TestFlight-*` artifact and upload:

```sh
asc --profile WOLFGANG builds upload \
  --app 6852465558 --ipa ./ObjectScanner.ipa \
  --wait --test-notes 'Test object photogrammetry, turntable, TrueDepth point clouds, room capture, library, and exports on supported real hardware.' \
  --locale en-US
```

After processing, explicitly assign the build to the intended TestFlight group.
Internal testing is distinct from external testing; external testers may require
Beta App Review. Never report external availability from upload success alone.

## Compliance and limitations

The inspected app uses Apple's capture/reconstruction frameworks and contains
no custom cryptography or networking implementation. The build declares
`ITSAppUsesNonExemptEncryption = NO`; reassess this if adding encrypted features.
The upstream Apache-2.0 LICENSE and NOTICE are bundled as resources as well as
retained at the repository root. Core scanning needs real sensor hardware:
CI verifies build/signing, not on-device scan quality or runtime behavior.
