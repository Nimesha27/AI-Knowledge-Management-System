import subprocess
import sys
from datetime import datetime


def run_step(name: str, command: list[str]):
    print(f"\n🚀 Starting: {name}")

    result = subprocess.run(command, capture_output=True, text=True)

    if result.stdout:
        print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        raise RuntimeError(f"Step failed: {name}")

    print(f"✅ Completed: {name}")


def main():
    print("=" * 80)
    print(f"Lunim Intelligence Pipeline Started: {datetime.utcnow().isoformat()}")
    print("=" * 80)

    steps = [
        ("Clean documents", [sys.executable, "-m", "scripts.clean_documents"]),
        ("Build canonical documents", [sys.executable, "-m", "scripts.build_canonical_documents"]),
        ("Chunk documents", [sys.executable, "-m", "scripts.chunk_documents"]),
        ("Embed chunks", [sys.executable, "-m", "scripts.embed_chunks"]),
        ("Build topics", [sys.executable, "-m", "scripts.build_topics"]),
        ("Build knowledge objects", [sys.executable, "-m", "scripts.build_knowledge_objects"]),
    ]

    for name, command in steps:
        run_step(name, command)

    print("=" * 80)
    print("✅ Lunim Intelligence Pipeline Finished")
    print("=" * 80)


if __name__ == "__main__":
    main()
