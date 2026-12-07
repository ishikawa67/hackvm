from .code import Code


class SymbolTable:
    """Track predefined symbols, ROM labels, and allocated RAM variables."""

    def __init__(self) -> None:
        self._addresses = {
            "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
            "SCREEN": 16384, "KBD": 24576,
        }
        self._addresses.update({f"R{index}": index for index in range(16)})
        self._next_variable = 16

    def add_entry(self, symbol: str, address: int) -> None:
        if self.contains(symbol):
            raise ValueError(f"Symbol already defined: {symbol}")
        if not 0 <= address <= Code.MAX_ADDRESS:
            raise ValueError(f"Symbol address out of range: {address}")
        self._addresses[symbol] = address

    def contains(self, symbol: str) -> bool:
        return symbol in self._addresses

    def get_address(self, symbol: str) -> int:
        return self._addresses[symbol]

    def resolve(self, symbol: str) -> int:
        if not self.contains(symbol):
            self.add_entry(symbol, self._next_variable)
            self._next_variable += 1
        return self.get_address(symbol)
