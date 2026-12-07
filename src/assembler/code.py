class Code:
    """Encode Hack mnemonics and A-instruction addresses."""

    _DEST = {
        "": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111",
    }
    _COMP = {
        "0": "0101010", "1": "0111111", "-1": "0111010",
        "D": "0001100", "A": "0110000", "M": "1110000",
        "!D": "0001101", "!A": "0110001", "!M": "1110001",
        "-D": "0001111", "-A": "0110011", "-M": "1110011",
        "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
        "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
        "D+A": "0000010", "D+M": "1000010",
        "D-A": "0010011", "D-M": "1010011",
        "A-D": "0000111", "M-D": "1000111",
        "D&A": "0000000", "D&M": "1000000", "M&D": "1000000",
        "D|A": "0010101", "D|M": "1010101", "M|D": "1010101",
    }
    _JUMP = {
        "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
    }
    MAX_ADDRESS = 32767

    @staticmethod
    def _encode(table: dict[str, str], field: str, mnemonic: str) -> str:
        try:
            return table[mnemonic]
        except KeyError:
            raise ValueError(f"Unknown {field} mnemonic: {mnemonic!r}") from None

    @classmethod
    def dest(cls, mnemonic: str) -> str:
        return cls._encode(cls._DEST, "dest", mnemonic)

    @classmethod
    def comp(cls, mnemonic: str) -> str:
        return cls._encode(cls._COMP, "comp", mnemonic)

    @classmethod
    def jump(cls, mnemonic: str) -> str:
        return cls._encode(cls._JUMP, "jump", mnemonic)

    @classmethod
    def a_instruction(cls, address: int) -> str:
        if not 0 <= address <= cls.MAX_ADDRESS:
            raise ValueError(f"A-instruction address out of range: {address}")
        return f"0{address:015b}"

    @classmethod
    def c_instruction(cls, dest: str, comp: str, jump: str) -> str:
        return "111" + cls.comp(comp) + cls.dest(dest) + cls.jump(jump)
