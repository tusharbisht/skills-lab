"""Seed Weaviate with synthetic insurance claims data."""

import json
import sys
from pathlib import Path

from weaviate_client import get_client, create_schema, load_claims, get_object_count


def main():
    data_path = Path(__file__).parent / "insurance_data" / "claims.json"
    if not data_path.exists():
        print(f"Error: {data_path} not found")
        sys.exit(1)

    with open(data_path) as f:
        claims = json.load(f)

    print(f"Loaded {len(claims)} claims from {data_path}")

    client = get_client()
    try:
        print("Creating schema...")
        result = create_schema(client)
        print(f"  {result['message']}")

        print("Loading claims into Weaviate...")
        result = load_claims(client, claims)
        print(f"  Loaded: {result['total']}, Failed: {result['failed']}")

        count = get_object_count(client)
        print(f"  Total objects in collection: {count}")

        print("\nDone! Weaviate is ready for the lab.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
