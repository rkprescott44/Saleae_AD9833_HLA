"""
AD9833 High Level Analyzer for Saleae Logic.

Decodes SPI traffic into AD9833 register commands.
For more information: https://support.saleae.com/extensions/high-level-analyzer-extensions
"""

from saleae.analyzers import HighLevelAnalyzer, AnalyzerFrame, StringSetting, NumberSetting, ChoicesSetting


# High level analyzers must subclass the HighLevelAnalyzer class.
class Hla(HighLevelAnalyzer):
    """
    High Level Analyzer.

    For more information: https://www.analog.com/en/products/ad9833.html
    """

    # Reference clock (MCLK) frequency in Mhz
    mclk = NumberSetting(label='MCLK (MHz)', min_value=1, max_value=25)

    # Define how Logic 2 interface will show the results
    result_types = {
        'ad9833_control': {
            'format': 'CTRL: {{data.flags}}'
        },
        'ad9833_freq': {
            'format': 'FREQ{{data.reg}}: LSB:{{data.lsb_val}}Hz / MSB:{{data.msb_val}}Hz'
        },
        'ad9833_phase': {
            'format': 'SET PHASE{{data.reg}}: {{data.val_rad}} rad'
        }
    }

    def __init__(self):
        # We store partial bytes here if the SPI analyzer is set to 8-bit mode
        self.first_byte = None
        self.mclk_hz = self.mclk * 1_000_000

    def decode_control(self, val, frame):
        """
        Decodes the 16-bit Control Register (D15=0, D14=0).
        Focuses on Waveform shape, reset state, and register selection bits
        """
        flags = []

        # Only show reset if active
        if val & (1 << 8): # D8: RESET
            flags.append("RESET")

        # Only show sleep if active
        if (val & (1 << 7)) or (val & (1 << 6)):    #D7 (SLEEP1) and D6 (SLEEP12)
            flags.append("SLEEP")

        # Waveform Selection (Triangle, Sine, Square)
        opbitw = (val >> 5) & 1     # D5: OPBITW
        sign_pib = (val >> 1) & 1   # D1: SIGN_PIB
        div2 = (val >> 3) & 1       # D3: DIV2 (only relevant when OPBITW is 1)

        if opbitw == 1:
            # When OPBITW is 1, it's a Triangle wave (if DIV2 is 0)
            # or a specific DAC output.
            waveform = "TRIANGLE" if div2 == 0 else "DAC_OUT"
        else:
            # When OPBITW is 0, SIGN_PIB determines Sine vs Square
            waveform = "SQUARE" if sign_pib == 1 else "SINE"

        flags.append(waveform)

        # Register Selection (See which FREQ/PHASE regs are active)
        f_reg = "FSEL0" if not (val & (1 << 11)) else "FSEL1"
        p_reg = "PSEL0" if not (val & (1 << 10)) else "PSEL1"
        flags.append(f"{f_reg}/{p_reg}")

        # Join for display
        display_string = " | ".join(flags)

        # --- FULL DETAIL LOGIC ---
        # Map every bit into the dictionary for the Data Table and Sidebar
        return AnalyzerFrame('ad9833_control', frame.start_time, frame.end_time, {
            'flags': display_string,
            'raw_hex': hex(val),
            'B28': "28b Write" if (val & (1 << 13)) else "14b Write",
            'HLB': "MSB" if (val & (1 << 12)) else "LSB",
            'FSEL': f_reg,
            'PSEL': p_reg,
            'RESET': "Active" if (val & (1 << 8)) else "Reset",
            'SLEEP1': "MCLK Disabled" if (val & (1 << 7)) else "MCLK Enabled",
            'SLEEP12': "DAC Disabled" if (val & (1 << 6)) else "DAC Enabled",
            'OPBITW': "Digital" if opbitw else "Analog",
            'DIV2': "Full" if div2 else "Half",
            'SIGN_PIB': "MSB/2" if sign_pib else "Sine ROM",
            'MODE': "Triangle" if (val & (1 << 1)) else "Sinusoidal",
            'description': f"Control Register: {display_string}"
        })

    def decode_freq(self, val, reg_num, frame):
        """
        Decodes a Frequency Register write (D15=0, D14=1 for FREQ0 or D15=1, D14=0 for FREQ1).
        
        CURRENTLY ONLY SUPPORTS 14-BIT MODE
        """
        # Mask 2 MSB address bits to get the 14-bit data
        raw_data = val & 0x3FFF 
        mclk_hz = self.mclk * 1_000_000

        # CURRENTLY ONLY SUPPORTS 14-BIT MODE
        # Case 1: This is the LSB (Bits 0-13)
        lsb_freq = (mclk_hz / (2**28)) * raw_data

        # Case 2: This is the MSB (Bits 14-27)
        # We shift the raw_data up by 14 bits before doing the math
        msb_freq = (mclk_hz / (2**28)) * (raw_data << 14)

        return AnalyzerFrame('ad9833_freq', frame.start_time, frame.end_time, {
            'reg': reg_num,
            'lsb_val': round(lsb_freq, 2),
            'msb_val': round(msb_freq, 2),
            'raw_hex': hex(raw_data),
            'description': f"FREQ{reg_num} update: {lsb_freq}Hz (if LSB) or {msb_freq}Hz (if MSB)"
        })

    def decode_phase(self, val, frame):
        """
        Decodes a Phase Register write (D15=1, D14=1).
        D13 selects PHASE0 (0) or PHASE1 (1).
        The data is 12-bit.
        """
        # D13 identifies PHASE0 vs PHASE1
        reg_num = (val >> 13) & 0x01

        # Bits D11 to D0 are the data
        raw_phase = val & 0x0FFF

        # Phase (degrees) = raw_phase * (360 / 4096)
        phase_deg = round(raw_phase * (360.0 / 4096.0), 2)

        return AnalyzerFrame('ad9833_phase', frame.start_time, frame.end_time, {
            'reg': reg_num,
            'val_deg': phase_deg,
            'raw_hex': hex(raw_phase),
            'description': f"Set PHASE{reg_num} to {phase_deg}°"
        })
    