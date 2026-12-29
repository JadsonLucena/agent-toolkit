# Plugin branding

Both plugin formats use the same original grayscale icon: a flat-top hexagon
with separated code chevrons, a robot face and a check in the viewer's right
eye. The white tile and transparent rounded corners preserve contrast against
light and dark surfaces.

| Optical size | Editable source | Committed PNG sizes |
| --- | --- | --- |
| Micro (pixel-aligned, simplified face and check) | [icon-micro.svg](icon-micro.svg) | [16](icon-16.png) |
| Compact (larger breaks, stronger eyes and strokes) | [icon-compact.svg](icon-compact.svg) | [24](icon-24.png), [32](icon-32.png) |
| Full (regular geometric outline and rounded face) | [icon.svg](icon.svg) | [48](icon-48.png), [64](icon-64.png), [128](icon-128.png), [256](icon-256.png), [512](icon-512.png) |

The micro and compact masters intentionally differ from the full master; do not
regenerate the smallest sizes from the large PNG. The SVG masters contain no
external resources or scripts. To regenerate the committed PNGs with Inkscape,
run from the repository root:

    inkscape assets/branding/icon-micro.svg -w 16 -h 16 -o assets/branding/icon-16.png
    for n in 24 32; do
      inkscape assets/branding/icon-compact.svg -w "$n" -h "$n" -o "assets/branding/icon-$n.png"
    done
    for n in 48 64 128 256 512; do
      inkscape assets/branding/icon.svg -w "$n" -h "$n" -o "assets/branding/icon-$n.png"
    done

Cursor references the compact SVG so it retains the optically corrected
proportions when scaled by the host. Claude's directory listing references the
512 px PNG. These files do not guarantee that either host displays a custom icon
next to slash commands; verify the actual client and version before making that
claim.
