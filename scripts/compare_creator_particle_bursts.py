"""Compare fresh single-group burst scheduling using the pinned-source harness."""

from compare_creator_particle_births import main


if __name__ == "__main__":
    raise SystemExit(main(
        source_probe="tests/engine/creator_particle_burst_probe.js",
        native_probe="tests/engine/compare_creator_particle_bursts.gd",
        entry_script=__file__,
    ))
