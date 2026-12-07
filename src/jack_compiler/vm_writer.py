class VMWriter:

    def __init__(self, output):
        self._output = output

    def _write_line(self, command):
        self._output.write(command + "\n")

    def write_push(self, segment, index):
        self._write_line(f"push {segment} {index}")

    def write_pop(self, segment, index):
        self._write_line(f"pop {segment} {index}")

    def write_arithmetic(self, command):
        self._write_line(command)

    def write_label(self, label):
        self._write_line(f"label {label}")

    def write_goto(self, label):
        self._write_line(f"goto {label}")

    def write_if(self, label):
        self._write_line(f"if-goto {label}")

    def write_call(self, name, n_args):
        self._write_line(f"call {name} {n_args}")

    def write_function(self, name, n_locals):
        self._write_line(f"function {name} {n_locals}")

    def write_return(self):
        self._write_line("return")

    def close(self):
        self._output.close()
