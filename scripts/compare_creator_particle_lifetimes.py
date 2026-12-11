"""Compare original lifetime-module selector outputs with the native adapter."""

from compare_creator_particle_births import main


if __name__ == "__main__":
    raise SystemExit(main("tests/engine/creator_particle_lifetime_probe.js",
                         "tests/engine/compare_creator_particle_lifetimes.gd", __file__))
