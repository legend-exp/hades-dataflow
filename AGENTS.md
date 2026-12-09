# AI Agent Instructions

`hades-dataflow` implements the Python data processing for HADES HPGe
characterization measurements.

- The metadata that configures the processing is stored in
  [hades-metadata](https://github.com/legend-exp/hades-metadata) and is usually
  cloned locally in `./inputs`.
- Many tools are taken from the
  [legend-dataflow-scripts](https://github.com/legend-exp/legend-dataflow-scripts)
  package
- This is a simplified version of the
  [legend-dataflow](https://github.com/legend-exp/legend-dataflow) package,
  implementing the LEGEND-200 data processing.
- An implementation of the geometry of the setup is available in the
  [legend-pygeom-hades](https://github.com/legend-exp/legend-pygeom-hades)
  package.
