import argparse
import json

from backend.data.catalogue import generate

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--size", type=int, default=10000, choices=[1000, 5000, 10000, 25000, 50000]
    )
    args = parser.parse_args()
    print(json.dumps(list(generate(args.size))))
