"""Exercise all eleven queries against an in-memory SQLite fixture."""

import sqlite3
from contextlib import closing
from pathlib import Path


def run_queries(connection: sqlite3.Connection) -> list:
    connection.execute(
        "CREATE TABLE fooddata(Date TEXT, City, Region, Category, Product, Qty, UnitPrice, TotalPrice)"
    )
    connection.executemany(
        "INSERT INTO fooddata VALUES (?,?,?,?,?,?,?,?)",
        [
            ("2023-10-10", "B", "West", "Cookies", "Old", 99, 1, 99),
            ("2024-10-10", "A", "East", "Cookies", "Mint", 3, 2, 6),
            ("2024-10-11", "A", "East", "Cookies", "Oat", 1, 1, 1),
            ("2024-10-12", "A", "East", "Cookies", "Oat", 2, 1, 2),
            ("2024-12-10", "A", "East", "Cookies", "Mint", 1, 2, 2),
            ("2024-12-11", "A", "East", "Cookies", "Oat", 2, 1, 2),
            ("2024-01-01", "C", "North", "Other", "Zero", 0, 1, 0),
        ],
    )
    queries = Path(__file__).with_name("fooddata.sql").read_text().split(";")
    return [connection.execute(query).fetchall() for query in queries if query.strip()]


def main() -> None:
    if not __debug__:
        raise RuntimeError("Query checks require assertions enabled")
    with closing(sqlite3.connect(":memory:")) as connection:
        results = run_queries(connection)
    assert len(results) == 11
    assert results[0] == [("2024", 13)]
    assert results[1][0] == ("B", 99)
    assert results[2][0] == results[3][0] == ("A", "Cookies", "Oat", 5)
    assert results[4][0] == ("2024-10", 9)
    assert results[5] == [("2024-10", "Mint", 3), ("2024-10", "Oat", 3), ("2024-12", "Oat", 2)]
    assert [row[0] for row in results[6]] == ["2024-01", "2024-10", "2024-12"]
    assert results[7][0][1] == 8 / 6
    assert dict(results[8]) == {"East": 13 / 9, "North": None, "West": 1}
    assert results[9][0][-1] == results[10][0][-1] == 99
    print("11 SQL checks passed")


if __name__ == "__main__":
    main()
