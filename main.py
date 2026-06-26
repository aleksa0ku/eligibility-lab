import os
import sys
from pathlib import Path

from daytona import Daytona, DaytonaConfig


def load_local_env() -> None:
    env_file = Path(__file__).with_name(".env")
    if not env_file.exists():
        return

    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def main() -> int:
    load_local_env()

    api_key = os.getenv("DAYTONA_API_KEY")
    if not api_key:
        print("Error: set DAYTONA_API_KEY before creating a Daytona sandbox.")
        return 1

    config = DaytonaConfig(api_key=api_key)
    daytona = Daytona(config)

    sandbox = daytona.create()
    response = sandbox.process.code_run('print("Hello World from code!")')

    if response.exit_code != 0:
        print(f"Error: {response.exit_code} {response.result}")
        return response.exit_code

    print(response.result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
