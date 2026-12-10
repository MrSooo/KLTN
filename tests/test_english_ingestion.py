import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import a1_parse
import a2_edges
import a3_exceptions


def parse_text(text, expected=(1,)):
    tokens = a1_parse.tokenize(text)
    return a1_parse.parse(tokens.tokens, expected, prefix="ENG")


class EnglishIngestionTests(unittest.TestCase):
    def test_english_corpus_has_complete_hierarchy_and_citations(self):
        source = ROOT / "data" / "raw" / "en_statute.md"
        tokenized, parsed = a1_parse.load_parsed(source)
        self.assertEqual(parsed.errors, [])
        self.assertEqual([unit.number for unit in parsed.chapters], ["1", "2", "3", "4", "5"])
        self.assertEqual({unit.type for unit in parsed.units}, {"subsection", "paragraph"})

        units = {
            unit.id: {"id": unit.id, "type": unit.type, "number": unit.number,
                      "source_line": unit.source_line, "text": "\n".join(unit.parts)}
            for unit in (*parsed.chapters, *parsed.units)
        }
        edges = a2_edges.build_edges(units)
        self.assertEqual(a2_edges.check_edges(units, edges), [])
        refs, excluded, _ = a2_edges.find_refs(units)
        self.assertEqual(excluded, [])
        self.assertTrue(refs)
        ref_edges, unresolved = a2_edges.build_refs(units)
        self.assertEqual(a2_edges.check_refs(units, ref_edges, unresolved), [])
        self.assertIn(
            ("ENG2024.S4.SS2", "refers_to", "ENG2024.S4.SS1.Pb", "Subsection (1)(b)"),
            ref_edges,
        )

    def test_clauses_and_subparagraphs_are_ordered_and_attached(self):
        parsed = parse_text(
            "## Section 1. Heading\n"
            "(1) Base text.\n"
            "(a) Paragraph text.\n"
            "(i) Clause one.\n"
            "(A) Subparagraph one.\n"
            "(B) Subparagraph two.\n"
            "(ii) Clause two.\n"
            "(b) Paragraph two.\n"
        )
        self.assertEqual(parsed.errors, [])
        self.assertEqual(
            [unit.id for unit in parsed.units],
            ["ENG.S1.SS1", "ENG.S1.SS1.Pa", "ENG.S1.SS1.Pa.Ci",
             "ENG.S1.SS1.Pa.Ci.SPA", "ENG.S1.SS1.Pa.Ci.SPB",
             "ENG.S1.SS1.Pa.Cii", "ENG.S1.SS1.Pb"],
        )
        units = {
            unit.id: {"id": unit.id, "type": unit.type, "number": unit.number,
                      "source_line": unit.source_line}
            for unit in (*parsed.chapters, *parsed.units)
        }
        self.assertEqual(a2_edges.check_edges(units, a2_edges.build_edges(units)), [])

    def test_english_level_gaps_fail_closed(self):
        bad_documents = (
            "## Section 1. Heading\n(2) Subsection.\n",
            "## Section 1. Heading\n(1) Subsection.\n(b) Paragraph.\n",
            "## Section 1. Heading\n(1) Subsection.\n(a) Paragraph.\n(ii) Clause.\n",
            "## Section 1. Heading\n(1) Subsection.\n(a) Paragraph.\n(i) Clause.\n(B) Subparagraph.\n",
        )
        for document in bad_documents:
            with self.subTest(document=document):
                self.assertTrue(parse_text(document).errors)

    def test_enumerated_english_citation_cluster_resolves_each_item(self):
        phrase = "paragraphs (a), (b), and (c) of subsection (1) of Section 1"
        units = {
            "ENG.S1": {"id": "ENG.S1", "type": "section", "number": "1", "source_line": 1},
            "ENG.S1.SS1": {"id": "ENG.S1.SS1", "type": "subsection", "number": "1", "source_line": 2},
            "ENG.S1.SS1.Pa": {"id": "ENG.S1.SS1.Pa", "type": "paragraph", "number": "a", "source_line": 3},
            "ENG.S1.SS1.Pb": {"id": "ENG.S1.SS1.Pb", "type": "paragraph", "number": "b", "source_line": 4},
            "ENG.S1.SS1.Pc": {"id": "ENG.S1.SS1.Pc", "type": "paragraph", "number": "c", "source_line": 5},
            "ENG.S1.SS2": {"id": "ENG.S1.SS2", "type": "subsection", "number": "2",
                           "source_line": 6, "text": f"See {phrase}."},
        }
        refs, excluded, _ = a2_edges.find_refs(units)
        self.assertEqual(excluded, [])
        self.assertEqual([ref.phrase for ref in refs], [phrase])
        self.assertEqual(
            a2_edges.group_targets("ENG.S1.SS2", phrase, units),
            ["ENG.S1.SS1.Pa", "ENG.S1.SS1.Pb", "ENG.S1.SS1.Pc"],
        )
        edges, unresolved = a2_edges.build_refs(units)
        self.assertEqual(unresolved, [])
        self.assertEqual([edge[2] for edge in edges],
                         ["ENG.S1.SS1.Pa", "ENG.S1.SS1.Pb", "ENG.S1.SS1.Pc"])

    def test_corpus_english_not_apply_citations_form_exception_edges(self):
        source = ROOT / "data" / "raw" / "en_statute.md"
        tokenized, parsed = a1_parse.load_parsed(source)
        units = {
            unit.id: {"id": unit.id, "type": unit.type, "number": unit.number,
                      "source_line": unit.source_line, "text": "\n".join(unit.parts)}
            for unit in (*parsed.chapters, *parsed.units)
        }
        edges, handled, unhandled = a3_exceptions.find_exceptions(
            units, a2_edges.build_edges(units)
        )
        self.assertEqual(
            [(s, o) for s, _, o, _, _ in edges],
            [
                ("ENG2024.S1.SS2", "ENG2024.S1.SS1"),
                ("ENG2024.S1.SS3", "ENG2024.S1.SS2"),
                ("ENG2024.S2.SS2", "ENG2024.S2.SS1"),
                ("ENG2024.S3.SS2", "ENG2024.S3.SS1"),
                ("ENG2024.S4.SS2", "ENG2024.S4.SS1.Pb"),
                ("ENG2024.S5.SS3", "ENG2024.S5.SS2.Pb"),
            ],
        )
        self.assertEqual(len(handled), 6)
        self.assertEqual([case for case, _ in unhandled], ["ENG2024.S4.SS1.Pb"])
        self.assertEqual(
            a3_exceptions.check_exceptions(
                units, a2_edges.build_edges(units), edges, handled, unhandled
            ),
            [],
        )

    def test_unparseable_mixed_level_citation_is_rejected(self):
        units = {
            "ENG.S1": {"id": "ENG.S1", "type": "section", "number": "1", "source_line": 1},
            "ENG.S1.SS1": {"id": "ENG.S1.SS1", "type": "subsection", "number": "1",
                           "source_line": 2, "text": "See Section 1, subsection (1)."},
        }
        with self.assertRaisesRegex(ValueError, "mixed-level English citation"):
            a2_edges.find_refs(units)

    def test_invalid_item_in_enumerated_citation_is_rejected(self):
        phrase = "paragraphs (a), (1) of subsection (1) of Section 1"
        with self.assertRaisesRegex(ValueError, "unparseable English citation item"):
            a2_edges.group_targets("ENG.S1.SS2", phrase, {})

    def test_compound_subsection_paragraph_citation_is_strict(self):
        phrase = "Subsection (1)(b)"
        units = {
            "ENG.S1": {"id": "ENG.S1", "type": "section", "number": "1", "source_line": 1},
            "ENG.S1.SS1": {"id": "ENG.S1.SS1", "type": "subsection", "number": "1", "source_line": 2},
            "ENG.S1.SS1.Pb": {"id": "ENG.S1.SS1.Pb", "type": "paragraph", "number": "b", "source_line": 3},
            "ENG.S1.SS2": {"id": "ENG.S1.SS2", "type": "subsection", "number": "2",
                           "source_line": 4, "text": f"{phrase} shall not apply."},
        }
        self.assertEqual(
            a2_edges.group_targets("ENG.S1.SS2", phrase, units),
            ["ENG.S1.SS1.Pb"],
        )
        units["ENG.S1.SS2"]["text"] = "Subsection (1)(b)(i) shall not apply."
        with self.assertRaisesRegex(ValueError, "unparseable English citation suffix"):
            a2_edges.find_refs(units)


if __name__ == "__main__":
    unittest.main()
