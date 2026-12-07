
from pathlib import Path
import shutil


SOURCE_DIR = Path("projects/11")

WINDOWS_DIR = Path(
    "/mnt/c/Users/ishik/OneDrive/ドキュメント/"
    "HackVM/nand2tetris/projects/11"
)


def main():
    vm_files = sorted(SOURCE_DIR.glob("*/*.vm"))

    if not vm_files:
        print(f"No .vm files found in {SOURCE_DIR}")
        return

    success_count = 0
    failures = []

    for source_path in vm_files:
        relative_path = source_path.relative_to(SOURCE_DIR)
        destination_path = WINDOWS_DIR / relative_path

        try:
            destination_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            shutil.copy2(source_path, destination_path)

            print(f"Copied: {source_path} -> {destination_path}")
            success_count += 1

        except OSError as error:
            failures.append((source_path, error))
            print(f"FAILED: {source_path}: {error}")

    print()
    print(f"Total: {len(vm_files)}")
    print(f"Success: {success_count}")
    print(f"Failed: {len(failures)}")

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
