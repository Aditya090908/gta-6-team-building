# GTA VI Story Mode | Team Building at 87.12%

[Download both saves](https://raw.githubusercontent.com/Aditya090908/gta-6-team-building/main/Team-Building-87.12.zip)

Use **Manual 3** (v55) for the latest progress. The optional autosave (v1761) is 66 seconds earlier. Both were saved on December 28, 2026.

## Restore on Windows

These files use the Vodka 0.9.2 save layout. You need a compatible installation and an existing profile. Cross-account loading and other builds are untested.

1. Close the game and launcher. Back up your entire saves folder somewhere separate.
2. Extract the ZIP. Find the active profile directory containing your SARC folders under the launcher's saves directory. If the layout differs, stop and check compatibility.
3. Move your existing SARC0002 folder outside the profile. Copy the extracted folder beginning with SARC0002 into its place, keeping the full folder name and v55 subfolder. Leave Player and settings alone.
4. To replace your autosave too, repeat with SARC0015. Otherwise keep your existing autosave.
5. Open Story Mode and choose **Load Game > Manual 3 > Team Building**. If the save is missing or fails to load, close the game and launcher and restore your backup.

The small Team Building ZIP includes just those two slots. The ZIP passed integrity checks and both save headers show 87.12%. Loading on a second installation has not been tested.

SHA-256 for the ZIP

    41e6e702efb432a41580e5c2d4119030e49772428ce1827b101e1b2bd69d8c13

## Full offline collection

[Download the entire collection](https://github.com/Aditya090908/gta-6-team-building/archive/refs/heads/main.zip). Extract it to a writable folder before opening the tools. Back up your own saves and close the game before editing.

- **Story-slots.zip** includes all four slots, from Swamped and Girls' Trip through Team Building. Restore only the slots you want.
- **VI-BuckMe** includes the Missions, Garage, Characters and Wallet launchers and Python sources. Use Windows Python 3.13 with Tk installed in the default per-user location. The editors expect the default Vodka save layout and Manual 3. Check the slot path in Wallet/editor.py before editing.
- **GTA VI Missions.cmd** opens 38 active checkpoints. For the other 197, choose View Trash, select the entries, choose Recover selected and return to the library. Restore original writes to Manual 3. These are 235 snapshots, including repeat missions.
- **Installed-mods.zip** contains the installed Kerosene assets and preferences, ViceHook and its loader. The original Kerosene distribution with installation instructions and licenses is in VI-BuckMe. Use only with a compatible offline setup. Back up existing mods before replacing them. No game or runtime is included.

## Credits

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

[Original project support](https://savegarage.dev/support). The editors are unofficial modified versions, independently maintained. See Wallet/GarageSrc and Wallet/StatsSource for the GPLv3 license and additional notices. The four editor interfaces include added attribution and credits dated 2026-12-29.
