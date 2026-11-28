"""Run with python <wave skills folder>/wave-plan/scripts/test_layout.py.

Checks the shared reference of the wave skills, wave-plan/layout.md and the layout-*.md files beside it: their sizes,
the table "Files of this reference" and the references to their sections.
"""
from pathlib import Path
import re
import unittest

SKILLS = Path(__file__).resolve().parents[2]
FOLDER = SKILLS / "wave-plan"
LIMIT = 16000
HEADING = re.compile(r"#{2,6} (.*)")
# `layout.md`, "Name", "Another name": a reference and the whole chain of names that follows it.
REFERENCE = re.compile(r'layout\.md`?((?:,? "[^"]+")+)')
LINK = re.compile(r"""wave-plan/(layout[\w-]*\.md)#([^\s)\]`"']*)""")


def read(path):
    return path.read_text(encoding="utf-8")


def layout_files():
    return sorted(path.name for path in FOLDER.glob("layout*.md"))


def outside_fences(text):
    """The lines of a Markdown text that are not part of a fenced block."""
    fence = 0
    for line in text.splitlines():
        if fence:
            closing = re.fullmatch(r"\s*(`+)\s*", line)
            if closing and len(closing[1]) >= fence:
                fence = 0
            continue
        opening = re.match(r"\s*(`{3,})[^`]*$", line)
        if opening:
            fence = len(opening[1])
        else:
            yield line


def headings(path):
    return [match[1].strip() for line in outside_fences(read(path)) if (match := HEADING.match(line))]


def table():
    """The rows of "Files of this reference" as (file name, section names)."""
    rows = []
    inside = False
    for line in outside_fences(read(FOLDER / "layout.md")):
        if re.match(r"#{1,6} ", line):
            inside = line.rstrip() == "## Files of this reference"
        elif inside:
            row = re.match(r"\|\s*`([^`]+)`\s*\|(.*)\|\s*$", line)
            if row:
                rows.append((row[1], [section.strip() for section in row[2].split(" · ")]))
    return rows


def anchor(heading):
    return re.sub(r"[^\w\- ]|_", "", heading.lower()).replace(" ", "-")


class LayoutTest(unittest.TestCase):
    def assert_no_problems(self, problems):
        if problems:
            self.fail("\n" + "\n".join(problems))

    def test_sizes(self):
        problems = []
        for name in layout_files():
            size = len((FOLDER / name).read_bytes().replace(b"\r\n", b"\n"))
            if size > LIMIT:
                problems.append(f"{name}: {size} bytes, at most {LIMIT}")
        self.assert_no_problems(problems)

    def test_table_names_the_files(self):
        files = layout_files()
        named = [name for name, _ in table()]
        problems = [f"{name}: not in the table of layout.md" for name in files if name not in named]
        problems += [f"{name}: in the table of layout.md, but there is no such file"
                     for name in named if name not in files]
        problems += [f"{name}: has more than one row in the table of layout.md"
                     for name in sorted(set(named)) if named.count(name) > 1]
        self.assert_no_problems(problems)

    def test_headings_are_in_the_table(self):
        rows = dict(table())
        self.assert_no_problems([f'{name}: heading "{heading}" is not in its row of the table'
                                 for name in layout_files()
                                 for heading in headings(FOLDER / name)
                                 if heading not in rows.get(name, [])])

    def test_table_sections_are_in_the_files(self):
        files = layout_files()
        problems = []
        for name, sections in table():
            if name not in files:
                continue
            found = headings(FOLDER / name)
            text = " ".join(" ".join(outside_fences(read(FOLDER / name))).split())
            for section in sections:
                bold = (f"**{section}**", f"**{section}.**", f"**{section}:**")
                if section not in found and not any(form in text for form in bold):
                    problems.append(f'{name}: "{section}" is in its row, but is no heading and no bold name there')
        self.assert_no_problems(problems)

    def test_each_section_is_in_one_row(self):
        seen = {}
        problems = []
        for name, sections in table():
            for section in sections:
                if section in seen:
                    problems.append(f'"{section}" is in the rows of {seen[section]} and {name}')
                seen[section] = name
        self.assert_no_problems(problems)

    def test_references_name_sections_of_the_table(self):
        known = {section for _, sections in table() for section in sections}
        problems = []
        for path in sorted(SKILLS.rglob("*.md")):
            if path.name == "CHANGELOG.md":
                continue
            for chain in REFERENCE.findall(" ".join(read(path).split())):
                for section in re.findall(r'"([^"]+)"', chain):
                    # A name that starts with "<" is a placeholder, not a section.
                    if section not in known and not section.startswith("<"):
                        problems.append(f'{path.relative_to(SKILLS).as_posix()}: layout.md, "{section}" '
                                        "is not in the table of layout.md")
        self.assert_no_problems(problems)

    def test_links_of_the_repository_docs(self):
        documents = [path for path in (SKILLS.parent / "README.md", SKILLS.parent / "CONTRIBUTING.md")
                     if path.is_file()]
        if not documents:
            self.skipTest("no README.md or CONTRIBUTING.md beside the skills folder (an installed copy)")
        files = layout_files()
        anchors = {name: {anchor(heading) for heading in headings(FOLDER / name)} for name in files}
        self.assert_no_problems([f"{path.name}: link wave-plan/{name}#{target} names no heading of that file"
                                 for path in documents
                                 for name, target in LINK.findall(read(path))
                                 if target not in anchors.get(name, ())])


if __name__ == "__main__":
    unittest.main()
