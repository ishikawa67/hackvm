class SymbolTable:

    def __init__(self):
        self._class_symbols = {}
        self._subroutine_symbols = {}

        self._counts = {
            "static": 0,
            "field": 0,
            "arg": 0,
            "var": 0,
        }

    def start_subroutine(self):
        self._subroutine_symbols = {}

        self._counts["arg"] = 0
        self._counts["var"] = 0

    def var_count(self, kind):
        return self._counts[kind]

    def define(self, name, type, kind):
        index = self._counts[kind]

        symbol = {
            "type": type,
            "kind": kind,
            "index": index,
        }

        if kind in ("static", "field"):
            self._class_symbols[name] = symbol
        else:
            self._subroutine_symbols[name] = symbol

        self._counts[kind] += 1

    def index_of(self, name):
        return self._lookup(name)["index"]

    def kind_of(self, name):
        return self._lookup(name)["kind"]

    def type_of(self, name):
        return self._lookup(name)["type"]

    def _lookup(self, name):
        if name in self._subroutine_symbols:
            return self._subroutine_symbols[name]

        return self._class_symbols[name]