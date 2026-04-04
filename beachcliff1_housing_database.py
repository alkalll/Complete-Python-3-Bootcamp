"""
Beachcliff I Housing Database - Rocky River, Ohio 44116
Sources: Zillow, Redfin, BlockShopper, city-data.com
Data compiled: April 2026

Beachcliff I is in northeast Rocky River, OH along Lake Erie.
Streets: Beach Cliff Blvd, Kensington Oval, Frazier Dr, Wagar Rd,
         Avalon Dr, Parkside Dr, Morewood Pkwy, Lake Rd
"""

import sqlite3
import csv
import os

# ── Raw property data ──────────────────────────────────────────────────────────
# Columns: address, street, city, state, zip, beds, baths, sqft,
#          year_built, last_sold_date, last_sold_price, zestimate,
#          lot_size_sqft, property_type, notes
PROPERTIES = [
    # ── Beach Cliff Blvd ──────────────────────────────────────────────────────
    ("19130 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("19331 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     5, 4.5, 3773, None, "2020-05", 675000, None, None, "Single Family", ""),
    ("19433 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     5, 4.5, 3343, 1937, "2011-01", 650000, 1255700, None, "Single Family", ""),
    ("19462 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     4, 5, 3575, 1924, None, None, 733700, None, "Single Family", ""),
    ("19488 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("19565 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("19640 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     4, 4, 2168, 1923, "2018-06", 585000, 1180900, None, "Single Family", ""),
    ("19690 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     5, 2.5, 3760, None, "2022-06", 1500000, None, None, "Single Family", ""),
    ("19695 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     3, 1.5, None, None, "1996-11", 224000, None, None, "Single Family", ""),
    ("19700 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     5, 3.5, 5290, None, "2022-04", 650000, None, None, "Single Family", ""),
    ("19790 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     3, 3, 2184, 1927, "2022-06", 695000, None, None, "Single Family", ""),
    ("19859 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     None, None, 2476, None, "2024-08", 1250000, None, None, "Single Family", ""),
    ("19891 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("19930 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     5, 4, 3880, 1961, "2022-06", 1250000, None, None, "Single Family", ""),
    ("20051 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20179 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     3, 3, 3245, 1952, "2020-02", 650000, 968900, None, "Single Family",
     "Frank Lloyd Wright inspired, lake views"),
    ("20198 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20689 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     4, 1.5, 1672, None, "2022-12", 510000, None, None, "Single Family", ""),
    ("20728 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     4, 3.5, 3314, None, "1986-09", 290000, None, None, "Single Family", ""),
    ("20781 Beach Cliff Blvd", "Beach Cliff Blvd", "Rocky River", "OH", "44116",
     4, 2.5, 3200, None, "2020-12", 865000, None, None, "Single Family", ""),

    # ── Kensington Oval ───────────────────────────────────────────────────────
    ("55 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     4, 3.5, 3579, 1928, "1991-09", 595000, 1469000, None, "Single Family", ""),
    ("60 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     6, 9, 14284, 2000, "2019-12", 6399000, 4494500, None, "Single Family",
     "Luxury estate; Lake Erie views"),
    ("65 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     6, 5, 4739, 1926, "2013-12", 1150000, 1839100, None, "Single Family",
     "Tudor with Lake Erie views"),
    ("75 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("85 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("107 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     4, 4, 2251, 1936, "1999-07", 465000, 1049600, None, "Single Family", ""),
    ("125 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     5, 5, 2744, None, None, None, 1233500, None, "Single Family",
     "Listed at $1,233,500"),
    ("191 Kensington Oval", "Kensington Oval", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),

    # ── Frazier Dr ────────────────────────────────────────────────────────────
    ("19420 Frazier Dr", "Frazier Dr", "Rocky River", "OH", "44116",
     5, 6, 3343, 1925, "2021-06", 2150000, 2041000, None, "Single Family", ""),
    ("19431 Frazier Dr", "Frazier Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("19486 Frazier Dr", "Frazier Dr", "Rocky River", "OH", "44116",
     4, 6, 8600, 2008, None, None, 3829700, None, "Single Family",
     "Modern luxury build"),
    ("19520 Frazier Dr", "Frazier Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("19917 Frazier Dr", "Frazier Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20075 Frazier Dr", "Frazier Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),

    # ── Wagar Rd (Beachcliff I section – lower address numbers) ───────────────
    ("330 Wagar Rd", "Wagar Rd", "Rocky River", "OH", "44116",
     4, 2.5, 3598, 1956, None, None, 1461700, None, "Single Family",
     "Lakefront area"),
    ("471 Wagar Rd", "Wagar Rd", "Rocky River", "OH", "44116",
     4, 4, 5797, 1955, "2019-12", 1075000, 1501300, None, "Single Family", ""),
    ("761 Wagar Rd", "Wagar Rd", "Rocky River", "OH", "44116",
     3, 3, 2370, 1932, "2021-07", 415000, 498100, None, "Single Family", ""),

    # ── Avalon Dr ─────────────────────────────────────────────────────────────
    ("20801 Avalon Dr", "Avalon Dr", "Rocky River", "OH", "44116",
     5, 5, 4064, 1928, "2020-09", 810000, None, None, "Single Family", ""),
    ("21641 Avalon Dr", "Avalon Dr", "Rocky River", "OH", "44116",
     5, 4, 3333, 1927, "2021-09", None, None, None, "Single Family", ""),

    # ── Parkside Dr ───────────────────────────────────────────────────────────
    ("20160 Parkside Dr", "Parkside Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20178 Parkside Dr", "Parkside Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20190 Parkside Dr", "Parkside Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),

    # ── Morewood Pkwy ─────────────────────────────────────────────────────────
    ("364 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("365 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("570 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("1041 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20599 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20606 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     3, 1.5, 1778, 1929, "2016-06", 356000, None, None, "Single Family", ""),
    ("20638 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Single Family", ""),
    ("20704 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     4, 3, 2137, 1935, "2021-12", 500000, None, None, "Single Family", ""),
    ("20729 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     4, 3, 2733, 1936, "2018-07", 393000, None, None, "Single Family", ""),
    ("20913 Morewood Pkwy", "Morewood Pkwy", "Rocky River", "OH", "44116",
     4, 3, 2363, 1940, "2020-08", 525000, None, None, "Single Family", ""),

    # ── Beachcliff Row Dr (townhome/condo community within neighborhood) ───────
    ("1 Beachcliff Row Dr", "Beachcliff Row Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Condo/Townhome", ""),
    ("11 Beachcliff Row Dr", "Beachcliff Row Dr", "Rocky River", "OH", "44116",
     3, 3.5, 2284, 2006, None, None, 457500, None, "Condo/Townhome", ""),
    ("501 Beachcliff Row Dr", "Beachcliff Row Dr", "Rocky River", "OH", "44116",
     3, 3.5, 2306, None, "2023-07", 719900, None, None, "Condo/Townhome", ""),
    ("503 Beachcliff Row Dr", "Beachcliff Row Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Condo/Townhome", ""),
    ("507 Beachcliff Row Dr", "Beachcliff Row Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Condo/Townhome", ""),
    ("514 Beachcliff Row Dr", "Beachcliff Row Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Condo/Townhome", ""),
    ("540 Beachcliff Row Dr", "Beachcliff Row Dr", "Rocky River", "OH", "44116",
     None, None, None, None, None, None, None, None, "Condo/Townhome", ""),
]

COLUMNS = [
    "address", "street", "city", "state", "zip",
    "beds", "baths", "sqft", "year_built",
    "last_sold_date", "last_sold_price", "zestimate",
    "lot_size_sqft", "property_type", "notes",
]


def build_csv(path="beachcliff1_housing.csv"):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        writer.writerows(PROPERTIES)
    print(f"CSV written → {path}  ({len(PROPERTIES)} properties)")


def build_sqlite(path="beachcliff1_housing.db"):
    if os.path.exists(path):
        os.remove(path)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE properties (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            address        TEXT NOT NULL,
            street         TEXT,
            city           TEXT,
            state          TEXT,
            zip            TEXT,
            beds           REAL,
            baths          REAL,
            sqft           INTEGER,
            year_built     INTEGER,
            last_sold_date TEXT,
            last_sold_price INTEGER,
            zestimate      INTEGER,
            lot_size_sqft  INTEGER,
            property_type  TEXT,
            notes          TEXT
        )
    """)
    cur.executemany(
        f"INSERT INTO properties ({', '.join(COLUMNS)}) VALUES ({', '.join(['?']*len(COLUMNS))})",
        PROPERTIES,
    )
    conn.commit()

    # Quick summary
    cur.execute("SELECT COUNT(*) FROM properties")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM properties WHERE sqft IS NOT NULL")
    with_sqft = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM properties WHERE zestimate IS NOT NULL")
    with_zestimate = cur.fetchone()[0]
    cur.execute("SELECT AVG(zestimate) FROM properties WHERE zestimate IS NOT NULL")
    avg_z = cur.fetchone()[0]
    cur.execute("SELECT AVG(sqft) FROM properties WHERE sqft IS NOT NULL")
    avg_sqft = cur.fetchone()[0]

    conn.close()
    print(f"SQLite DB written → {path}")
    print(f"  Total properties  : {total}")
    print(f"  With sqft data    : {with_sqft}")
    print(f"  With Zestimate    : {with_zestimate}")
    print(f"  Avg Zestimate     : ${avg_z:,.0f}" if avg_z else "  Avg Zestimate     : N/A")
    print(f"  Avg Sqft          : {avg_sqft:,.0f}" if avg_sqft else "  Avg Sqft          : N/A")


if __name__ == "__main__":
    build_csv()
    build_sqlite()
    print("\nDone. Open beachcliff1_housing.csv or beachcliff1_housing.db.")
