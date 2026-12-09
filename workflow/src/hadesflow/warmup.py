"""Import the heavy dependencies and fill the Numba cache, before parallel jobs start.

Run once with ``python -m hadesflow.warmup`` (the ``warmup`` pixi task). Numba
compiles a ``cache=True`` kernel and writes it to the on-disk cache at its first
use. Parallel jobs that race to write the same cache entry can crash. After the
warmup, the jobs only read the cache.
"""

# heavy imports stay inside the function, so that importing this module is cheap
# ruff: noqa: F401, PLC0415

from __future__ import annotations


def warm_numba_caches() -> None:
    """Import the heavy dependencies and compile their Numba kernels."""
    import daq2lh5
    import dspeed.utils
    import lgdo.types.vovutils
    import lh5.compression
    import matplotlib as mpl
    import pygama

    # dspeed.processors and lh5.compression load their members lazily, so a plain
    # import leaves the kernels uncompiled: load every member
    dspeed.utils.precompile_numba()
    for name in lh5.compression.__all__:
        getattr(lh5.compression, name)


if __name__ == "__main__":
    warm_numba_caches()
