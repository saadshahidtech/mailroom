import csv
import sys


def read_subscribers(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def count_by_group(rows):
    counts = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    return counts


def main(argv):
    if argv[1] == "subscribers":
        rows = read_subscribers("data/subscribers.csv")
        print(f"{len(rows)} subscribers")
        for group, n in count_by_group(rows).items():
            print(f"  {group}: {n}")


if __name__ == "__main__":
    main(sys.argv)
