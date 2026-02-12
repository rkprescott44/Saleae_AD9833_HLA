
  # AD9833 SPI High Level Analyzer

  This HLA decodes AD9833 Direct Digital Synthesis (DDS) chip SPI communications. It provides frame-by-frame analysis of control word writes and status register reads.

  ## Features

  - Decodes SPI control register writes
  - Displays frequency tuning word (FTW) values
  - Shows phase offset register settings
  - Identifies waveform type selection (sine, triangle, square)

  ## Requirements

  - Saleae Logic analyzer
  - AD9833 connected via SPI interface

  ## Installation

  1. Open the Logic app and navigate to Extensions
  2. Search for Extension and click Install

  ## Configuration
  
  SPI Configuration
  - SDA corresponds to MOSI, SCLK corresponds to Clock, and FSYNC corresponds to Enable
  - MSB First
  - 16 bits per transfer
  - CPOL=1, CPHA=0
  - Enable is active low

  AD9833_SPI Configuration
  - Input Analyzer set to SPI
  - MCLK (MHz) set to the external clock frequency into the AD9833 (Max 25Mhz)

  ## Usage

  1. Configure the SPI analyzer from the protocol analyzer menu (See "Configuration" above)
  2. Select the AD9833_SPI analyzer and configure (See "Configuration" above)
  3. Capture SPI traffic from your AD9833 device
  4. View decoded register values and frequency/phase settings in the results table

  ## Version

  0.0.1 - Initial release
  - Only supports 14-bit mode
