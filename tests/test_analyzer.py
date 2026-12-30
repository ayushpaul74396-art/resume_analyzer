"""Automated verification suite for Smart Resume Analyzer."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from analyzer import analyze_resume_text, detect_sections, extract_contact_info
from analyzer.parser import extract_text


SAMPLE_STRONG = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "sample_ai_resume.txt")
SAMPLE_WEAK = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "sample_weak_resume.txt")


class TestSmartResumeAnalyzer(unittest.TestCase):
    def setUp(self):
        self.strong_text = extract_text(SAMPLE_STRONG)
        self.weak_text = extract_text(SAMPLE_WEAK)

    def test_contact_extraction(self):
        contact = extract_contact_info(self.strong_text)
        self.assertEqual(contact["email"], "jane.doe@example.com")
        self.assertIsNotNone(contact["phone"])
        self.assertIn("github.com/janedoe", contact["github"])

    def test_section_detection(self):
        strong_sec = detect_sections(self.strong_text)
        self.assertTrue(strong_sec["education"])
        self.assertTrue(strong_sec["skills"])
        self.assertTrue(strong_sec["projects"])
        self.assertTrue(strong_sec["certifications"])
        self.assertTrue(strong_sec["experience"])

        weak_sec = detect_sections(self.weak_text)
        self.assertFalse(weak_sec["projects"])

    def test_strong_scores_higher_than_weak(self):
        strong_res = analyze_resume_text(self.strong_text, "AI / ML Engineer", "strong.txt")
        weak_res = analyze_resume_text(self.weak_text, "AI / ML Engineer", "weak.txt")
        self.assertGreater(strong_res["resume_score"], weak_res["resume_score"])
        self.assertGreater(strong_res["ats_score"], weak_res["ats_score"])
        self.assertGreaterEqual(strong_res["resume_score"], 75)
        self.assertLessEqual(weak_res["resume_score"], 45)

    def test_custom_jd_matching(self):
        jd = "Seeking an engineer experienced in Python, SQL, Flask, Scikit-learn, and Docker deployment."
        res = analyze_resume_text(self.strong_text, "AI / ML Engineer", "strong.txt", custom_jd=jd)
        self.assertEqual(res["target_role"], "Custom Job Description")
        self.assertIn("python", res["ats_details"]["matched_required"])
        self.assertIn("docker", res["ats_details"]["missing_required"])

    def test_flask_routes(self):
        from app import app
        app.config["TESTING"] = True
        with app.test_client() as client:
            r_home = client.get("/")
            self.assertEqual(r_home.status_code, 200)

            r_health = client.get("/api/health")
            self.assertEqual(r_health.status_code, 200)
            self.assertEqual(r_health.get_json()["status"], "ok")

            r_post = client.post(
                "/analyze",
                data={"resume_text": self.strong_text, "target_role": "AI / ML Engineer"},
                follow_redirects=True,
            )
            self.assertEqual(r_post.status_code, 200)
            self.assertIn(b"Parameter Score Breakdown", r_post.data)

            r_hist = client.get("/history")
            self.assertEqual(r_hist.status_code, 200)


if __name__ == "__main__":
    unittest.main()
