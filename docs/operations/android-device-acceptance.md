# Android device acceptance plan

**Primary acceptance device:** Samsung Galaxy A04e, Android 14.

The primary device is a real acceptance target, not a substitute for broader device coverage. Do not mark any row as passed until a genuine installed build has been tested and evidence recorded.

## Build and installation

- Build comes from a verified commit and a recorded CI/build job.
- Package identifier, app signing identity and version are recorded.
- Install, upgrade and uninstall/reinstall paths are checked on the physical device.
- No unnecessary permissions are requested.
- Cold start, warm start, background/resume and process recreation work without crashes.

## Performance and reliability

- Measure startup, memory use, storage use, battery impact and playback stability.
- Exercise low-storage behaviour and recoverable failures.
- Check touch targets, text scaling, contrast and screen-reader labels.
- Ensure background work is bounded and does not drain the battery.

## Connectivity

- Test slow and unstable mobile networks, loss of network, recovery and captive portals.
- Interrupt an upload or media session and verify that the server/client state is truthful.
- Do not claim offline playback until encrypted local storage, entitlement expiry, revocation and download rights are implemented and tested.

## Media experience

- Test real, rights-cleared media assets with known technical properties.
- Verify audio focus, headphone/Bluetooth routing, screen lock and incoming-call interruption.
- Verify video adaptation, seek, pause/resume and error handling when that capability is implemented.

## Evidence record

For every acceptance run, capture the build SHA, APK/AAB checksum, Android version, device model, test date, test cases, logs and defects. Do not use concept screenshots or prototype animations as evidence of a working product.
