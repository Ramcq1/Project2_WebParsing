"""
Project 2 - Python Web Page Parsing
Author: Rashaa McQueen

Description:
This program reads HTML tables from a URL or local HTML file
and writes the first table found to a CSV file.

It works for ANY webpage containing HTML tables.

Uses ONLY Python standard libraries.

How to Run:
    python read_html_table.py <URL|FILENAME>

Example:
    python read_html_table.py comparison.html
    python read_html_table.py https://en.wikipedia.org/wiki/Comparison_of_programming_languages
"""

import sys
import csv
import urllib.request
from html.parser import HTMLParser


def read_input(source):
    """
    Reads HTML content from URL or local file.
    """
    if source.startswith("http://") or source.startswith("https://"):
        with urllib.request.urlopen(source) as response:
            return response.read().decode("utf-8")
    else:
        with open(source, "r", encoding="utf-8") as file:
            return file.read()


class TableParser(HTMLParser):
    """
    Generic HTML table parser.
    Extracts all tables found in the HTML.
    """

    def __init__(self):
        super().__init__()
        self.in_table = False
        self.in_row = False
        self.in_cell = False

        self.tables = []
        self.current_table = []
        self.current_row = []
        self.current_cell = ""

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.in_table = True
            self.current_table = []
        elif tag == "tr" and self.in_table:
            self.in_row = True
            self.current_row = []
        elif tag in ("td", "th") and self.in_row:
            self.in_cell = True
            self.current_cell = ""

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell += data.strip()

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.in_cell:
            self.current_row.append(self.current_cell)
            self.in_cell = False
        elif tag == "tr" and self.in_row:
            if self.current_row:
                self.current_table.append(self.current_row)
            self.in_row = False
        elif tag == "table" and self.in_table:
            if self.current_table:
                self.tables.append(self.current_table)
            self.in_table = False


def write_csv(table, filename):
    """
    Writes table data to CSV file.
    """
    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        for row in table:
            writer.writerow(row)


def main():
    if len(sys.argv) != 2:
        print("Usage: python read_html_table.py <URL|FILENAME>")
        sys.exit(1)

    source = sys.argv[1]
    html = read_input(source)

    parser = TableParser()
    parser.feed(html)

    if not parser.tables:
        print("No tables found.")
        sys.exit(1)

    output_file = "programming_languages.csv"
    write_csv(parser.tables[0], output_file)

    print("Tables found:", len(parser.tables))
    print("CSV file created:", output_file)


if __name__ == "__main__":
    main()