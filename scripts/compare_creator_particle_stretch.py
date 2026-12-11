"""Compare source/native stretched billboard geometry using rendered foreground pixels."""

from compare_creator_particle_births import main


if __name__ == "__main__":
    raise SystemExit(main(
        source_probe="tests/engine/creator_particle_stretch_probe.js",
        native_probe="tests/engine/compare_creator_particle_stretch.gd",
        entry_script=__file__, graphical=True, description=__doc__,
    ))
