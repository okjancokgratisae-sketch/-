"""HTML presentation to PDF converter — CLI entry point."""
import argparse, sys

from . import convert


def main():
    p = argparse.ArgumentParser(
        description="Convert HTML presentations to PDF"
    )
    p.add_argument("input", help="Path or URL to the HTML presentation")
    p.add_argument("output", nargs="?", default=None,
                   help="Output PDF path (defaults to input name + .pdf)")
    p.add_argument("-w", "--width", type=int, default=1080,
                   help="Screenshot width in CSS pixels (default 1080)")

    args = p.parse_args()

    print(f"  input : {args.input}")
    print(f"  output: {args.output or args.input.rsplit('.', 1)[0] + '.pdf'}")
    print(f"  width : {args.width}px")

    try:
        result = convert(args.input, args.output, args.width)
        size = __import__("os").path.getsize(result)
        mb = size / 1024 / 1024
        print(f"\n✔ Done  → {result}  ({mb:.1f} MB)")
    except Exception as e:
        print(f"\n✘ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
