from pathlib import Path
from io import StringIO

from jack_analyzer.jack_tokenizer import JackTokenizer
from jack_compiler.vm_writer import VMWriter
from jack_compiler.compilation_engine import CompilationEngine


PROJECT_DIR = Path("projects/11")


def compile_file(source_path):
    output_path = source_path.with_suffix(".vm")
    source = source_path.read_text(encoding="utf-8")

    output = StringIO()

    engine = CompilationEngine(
        JackTokenizer(source),
        VMWriter(output)
    )
    engine.compile_class()

    output_path.write_text(output.getvalue(), encoding="utf-8")

    print(f"Generated: {output_path}")


def main():
    source_files = sorted(PROJECT_DIR.glob("*/*.jack"))

    if not source_files:
        print(f"No .jack files found in {PROJECT_DIR}")
        return

    success_count = 0
    failures = []

    for source_path in source_files:
        try:
            compile_file(source_path)
            success_count += 1
        except Exception as error:
            failures.append((source_path, error))
            print(f"FAILED: {source_path}: {error}")

    print()
    print(f"Total: {len(source_files)}")
    print(f"Success: {success_count}")
    print(f"Failed: {len(failures)}")

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()