import unittest

from app.services.ats_analyzer import analyze, extract_terms


class AtsAnalyzerTests(unittest.TestCase):
    def test_terms_are_derived_from_jd_and_match_case_insensitively(self):
        jd = "Coordinate vendor onboarding and improve customer retention."
        self.assertIn("onboarding", [term.lower() for term in extract_terms(jd)])
        result = analyze(jd, {"name": "A", "summary": "Improved customer retention", "projects": ["Vendor onboarding"]})
        self.assertIn("retention", [term.lower() for term in result["matched_keywords"]])
        self.assertNotIn("python", [term.lower() for term in result["jd_terms"]])

    def test_empty_resume_reports_structure_and_bounded_score(self):
        result = analyze("Build strong relationships", {})
        self.assertLessEqual(result["score"], 100)
        self.assertTrue(result["structure_warnings"])
        self.assertTrue(result["missing_keywords"])


if __name__ == "__main__":
    unittest.main()
