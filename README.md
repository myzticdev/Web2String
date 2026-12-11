# Web2String

![Web2String icon](src/pack.png)

Turn **1 cobweb into 9 string** with a shapeless crafting recipe. Web2String is a vanilla Minecraft Java datapack by [myzticdev](https://mc.myztic.dev/). Put a cobweb in any slot of your inventory crafting grid or a crafting table. The recipe can be used immediately by placing the cobweb manually.

![Minecraft Java crafting table showing one cobweb and an output of nine string](docs/Web2String-crafting-table.png)

## Downloads

Use [GitHub Releases](https://github.com/myzticdev/Web2String/releases). Development builds are available from the latest successful [Build and validate workflow](https://github.com/myzticdev/Web2String/actions/workflows/ci.yml).

| Minecraft Java | Datapack ZIP |
| --- | --- |
| 26.4 snapshots 1–10 | `Web2String-26.4-snapshot-1-10.zip` (preview) |
| 1.20.2–26.4 | `Web2String-1.20.2-26.4.zip` |
| 1.20–1.20.1 | `Web2String-1.20-1.20.1.zip` |
| 1.19.4 | `Web2String-1.19.4.zip` |
| 1.19–1.19.3 | `Web2String-1.19-1.19.3.zip` |
| 1.18.2 | `Web2String-1.18.2.zip` |
| 1.18–1.18.1 | `Web2String-1.18-1.18.1.zip` |
| 1.17–1.17.1 | `Web2String-1.17-1.17.1.zip` |
| 1.16.2–1.16.5 | `Web2String-1.16.2-1.16.5.zip` |
| 1.15–1.16.1 | `Web2String-1.15-1.16.1.zip` |
| 1.14–1.14.4 | `Web2String-1.14-1.14.4.zip` |
| 1.13–1.13.2 | `Web2String-1.13-1.13.2.zip` |

## Install

1. Select the ZIP for your Minecraft Java version. If you downloaded the All-Versions bundle, extract it first and select one inner ZIP.
2. Put that ZIP in your world's `datapacks/` folder. For multiplayer, install it on the server.
3. Reopen the world or run `/reload`, then confirm the pack appears in `/datapack list enabled`.

## Build

Use Python 3.11 or later.

```sh
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/build.py
```

The build writes 12 installable ZIPs, an All-Versions bundle, and SHA-256 checksums to `dist/`. Tests check recipe contents, overlay selection across the modern format range, and repeatable archives.
