# EX Network: repository and display-name migration

The existing GitHub repository was renamed in place to [xzcode/ex-network](https://github.com/xzcode/ex-network), retaining repository ID 1471614643. The public product name is **EX Network**. The former name Network EX remains a historical alias.

This is a naming-only change. No branch was merged, no pinned dependency or runtime security policy changed, and no release or deployment was made. All original branch acceptance statuses remain unchanged. Existing application and package IDs, Go module/import paths, command names, service names, protocol identifiers, state/credential locations and locked artwork are compatibility identities, not public branding. The old names intentionally remain wherever required by these contracts. Prior commits and their hashes are retained, including the core revision pinned by EX Battle.

## Application compatibility

- Desktop window, menu, tray, title and installer product name; Android display name and VPN session label; iOS display name, new VPN profile description and permission text; Web management console and user-facing service descriptions use EX Network. Existing mobile app IDs, Gradle project name, Xcode target/bundle IDs and Keychain keys remain unchanged.
- Keep `github.com/xzcode/network-ex`, npm and Rust package names, all sidecar/CLI filenames, service identity `NetworkEXAgent`, old Windows ProgramData and ProgramFiles paths, macOS Application Support path and managed split-DNS marker unchanged.
- New CI upload names use `ex-network-*`; generated historical files are unchanged. Pin the previous MSI UpgradeCode according to [Tauri's formula](https://v2.tauri.app/reference/config/#upgradecode). Product name affects OS-specific package/installer metadata and paths. Native install/upgrade testing (including NSIS, Linux package replacement and macOS app updates) is still required before release. Do not infer successful upgrades from preserving the identifier alone.


## Windows NSIS name-transition safety

Tauri's pinned 2.5.0 NSIS template uses the product name for the uninstall key and default install location. An unchanged bundle identifier or MSI UpgradeCode alone does not make this NSIS rename an in-place update. The new NSIS preinstall guard checks the old product's registered uninstall entry and blocks a second installation; it does not run the stored uninstall command, modify registry entries, remove services, or erase data.

Close the legacy desktop, uninstall only the old **Network EX** application through Windows Settings (do not choose application-data deletion), then install **EX Network**. Existing service/state paths are intentionally unchanged. This is a guarded manual transition, not a seamless automatic upgrade. Existing mobile installations and Linux/macOS package upgrade behavior require separate native verification.

The Windows name migration workflow downloads the exact still-retained prior installer from Actions run 45791414659, verifies its artifact identity and manifest, builds the new NSIS installer, verifies duplicate-install rejection and sentinel app-data preservation through user-directed uninstall/reinstall, then verifies the new native window title and uninstall. It does not install the privileged Agent service or connect to a network. The workflow fails if the old artifact has expired; native acceptance must not be claimed until it passes. No stable release is authorized.


## Windows migration verified (2026-12-02)

[Run 46846033811](https://github.com/xzcode/ex-network/actions/runs/46846033811), commit `a1f320ba10a808832d5c89aed901527abaf2d3e4`: PASS on a hosted Windows runner. The retained real old installer was verified and installed, the new installer blocked a duplicate with exit code 23, and explicit old-app uninstall / new-app install retained both test app-data sentinels. EX Network's actual window was visible; uninstall of the new app also preserved the sentinels. The new NSIS candidate was built as `EX Network_0.9.0_x64-setup.exe`. No privileged service or live network was exercised. This is a tested manual transition, not an in-place automatic upgrade.

## Linux and mobile follow-up

The Tauri DEB bundler derives Package from productName. Renaming therefore requires an explicit package transition: EX Network's new `ex-network` DEB declares Conflicts, Replaces and Provides for the old `network-ex` package. The compatibility alias is retained and existing binary names, service paths and user application IDs are unchanged. The native Linux gate installs the exact old Actions artifact, then asks APT to install the new DEB, verifies only the new package remains installed and both user-state markers survive installation/removal. This gate is opt-in (name-migration push marker or workflow dispatch); it requires the still-retained old artifact. It is not passed until observed in Actions.

macOS bundle display name and stable identifier, Android APK display label and application ID, and iOS app/extension display names and IDs are checked against actual generated output. New mobile artifact filenames start with EX-Network. For macOS replace the old application bundle deliberately rather than keeping duplicate apps; preserve user state and privileged Agent. No automatic macOS upgrade, signed Android/iOS upgrade, or mobile device runtime is certified by package metadata. Existing releases remain untouched.
