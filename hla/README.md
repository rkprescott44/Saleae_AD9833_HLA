
  # AD9833 SPI High Level Analyzer

  This HLA decodes AD9833 Direct Digital Synthesis (DDS) chip SPI communications. It provides frame-by-frame analysis of control word writes and status register reads.

  ## Features

  - Decodes SPI control register writes
  - Displays frequency tuning word (FTW) values
  - Shows phase offset register settings
  - Identifies waveform type selection (sine, triangle, square)

  ## Requirements

  - Saleae Logic analyzer with Python 3.7+
  - AD9833 connected via SPI interface

  ## Installation

  1. Open the Logic app and navigate to Extensions
  2. Select "Load Extension" and choose this directory

  ## Usage

  1. Capture SPI traffic from your AD9833 device
  2. Select this HLA analyzer from the protocol analyzer menu
  3. Set the correct SDATA/SCLK/FSYNC channels
  4. View decoded register values and frequency settings in the results table

  ## Version

  0.0.1 - Initial release
