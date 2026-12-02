# EX Network: repository and display-name migration

The existing GitHub repository was renamed in place to [xzcode/ex-network](https://github.com/xzcode/ex-network), retaining repository ID 1471614643. The public product name is **EX Network**. The former name Network EX remains a historical alias.

This is a naming-only change. No branch was merged, no pinned dependency or runtime security policy changed, and no release or deployment was made. All original branch acceptance statuses remain unchanged. Existing application and package IDs, Go module/import paths, command names, service names, protocol identifiers, state/credential locations and locked artwork are compatibility identities, not public branding. The old names intentionally remain wherever required by these contracts. Prior commits and their hashes are retained, including the core revision pinned by EX Battle.

## Application compatibility

- Desktop window, menu, tray, title and installer product name; Android display name and VPN session label; iOS display name, new VPN profile description and permission text; Web management console and user-facing service descriptions use EX Network. Existing mobile app IDs, Gradle project name, Xcode target/bundle IDs and Keychain keys remain unchanged.
- Keep `github.com/xzcode/network-ex`, npm and Rust package names, all sidecar/CLI filenames, service identity `NetworkEXAgent`, old Windows ProgramData and ProgramFiles paths, macOS Application Support path and managed split-DNS marker unchanged.
- New CI upload names use `ex-network-*`; generated historical files are unchanged. Pin the previous MSI UpgradeCode according to [Tauri's formula](https://v2.tauri.app/reference/config/#upgradecode). Product name affects OS-specific package/installer metadata and paths. Native install/upgrade testing (including NSIS, Linux package replacement and macOS app updates) is still required before release. Do not infer successful upgrades from preserving the identifier alone.
