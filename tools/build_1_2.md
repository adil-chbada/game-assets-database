# How 1.2 was built
`tools/build.sh` made one file for everything; the library is too heavy for that now (files over 524 MB do not fit in the shared folder).
- The Linux preset leaves out `model_library/nature` and `model_library/props`; `tools/pack_content.gd` puts them in `more.pck`, which the program loads when it is beside it.
- `tools/pack_originals.gd -- originals_<name>.pck <kind> ...` packs the untouched originals; also loaded when beside the program.
- Browser: `tools/pack_planets.gd -- <folder> 30`, then the Web preset with `--export-pack`.
