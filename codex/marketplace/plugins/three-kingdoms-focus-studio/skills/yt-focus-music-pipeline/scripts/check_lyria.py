"""Compare manually verified Lyria evidence. No network, generation or billing."""

import argparse
import re


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--stage", choices=("before", "candidate"), required=True)
    parser.add_argument("--interface", choices=("flow", "api"), required=True)
    parser.add_argument("--latest", required=True, help="Official name, e.g. Lyria 4")
    parser.add_argument("--selected", required=True, help="Picker label or API model ID")
    parser.add_argument("--result", help="Returned track label or API model ID")
    args = parser.parse_args()

    match = re.fullmatch(r"Lyria ([1-9][0-9]{0,3}(?:\.(?:0|[1-9][0-9]*))*)", args.latest)
    if not match or int(match.group(1).split(".")[0]) < 4:
        parser.error("Confirm the latest official release, minimum Lyria 4.")
    flow = args.interface == "flow"
    expected = args.latest if flow else "lyria-" + match.group(1)
    if args.selected != expected:
        parser.error("Selected model does not match the verified release and interface.")
    if args.stage == "candidate":
        labels = {expected}
        if flow:
            labels.add("Made with " + expected)
        if args.result not in labels:
            parser.error("Missing or mismatched result. Hold this candidate for review.")
    elif args.result is not None:
        parser.error("Use --stage candidate when checking a result.")

    print(f"{args.stage}: {expected} matches the supplied evidence.")


if __name__ == "__main__":
    main()
