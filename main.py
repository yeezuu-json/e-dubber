import os
import sys
import traceback

from app.index import App


def main():
    try:
        app = App()
        app.run()
    except Exception as error:
        print(f"Fatal startup error: {error}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
