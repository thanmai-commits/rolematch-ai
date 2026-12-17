"""Print a blinded, deterministic synthetic review worksheet as CSV."""

import csv
import random
import sys

from .run import corpus


def worksheet():
    data = corpus()
    pairs = [
        (i, j) for i in range(len(data["profiles"])) for j in range(len(data["jobs"]))
    ]
    random.Random(31).shuffle(pairs)
    writer = csv.writer(sys.stdout)
    writer.writerow(
        [
            "profile_id",
            "job_id",
            "resume_lines",
            "title",
            "posting_lines",
            "grade",
            "kinds_by_line",
            "support_by_line",
            "notes",
        ]
    )
    for i, j in pairs:
        q = data["jobs"][j]
        writer.writerow(
            [
                i,
                j,
                "\n".join(data["profiles"][i]["lines"]),
                q["title"],
                "\n".join(q["lines"]),
                "",
                "",
                "",
                "",
            ]
        )


if __name__ == "__main__":
    worksheet()
