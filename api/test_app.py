import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests

from app import app, load_candidates


class HiringAPITests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.inputs = {"job_description": "Python software engineer"}

    def test_candidates_load_independently_of_working_directory(self):
        previous = os.getcwd()
        with tempfile.TemporaryDirectory() as other:
            try:
                os.chdir(other)
                self.assertTrue(load_candidates())
            finally:
                os.chdir(previous)

    @patch("app.requests.post")
    def test_invalid_payload_never_calls_ollama(self, post):
        for route in ("basic_hiring", "advanced_hiring"):
            for payload in ([], {"job_description": "  "}, {**self.inputs, "model": 7}):
                with self.subTest(route=route, payload=payload):
                    response = self.client.post(f"/api/{route}", json=payload)
                    self.assertEqual(response.status_code, 400)
                    self.assertIn("error", response.json)
        post.assert_not_called()

    @patch("app.requests.post", side_effect=requests.Timeout)
    def test_ollama_timeout_is_reported_by_both_routes(self, post):
        for route in ("basic_hiring", "advanced_hiring"):
            response = self.client.post(f"/api/{route}", json=self.inputs)
            self.assertEqual(response.status_code, 504)
            self.assertEqual(response.json, {"error": "Ollama timed out"})
        self.assertEqual(post.call_args.kwargs["timeout"], (3.05, 45))

    @patch("app.requests.post")
    def test_malformed_response_is_not_reported_as_candidate_evaluation(self, post):
        post.return_value.json.return_value = {"response": 123}
        response = self.client.post("/api/basic_hiring", json=self.inputs)
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json, {"error": "Ollama response was missing generated text"})

    @patch("app.requests.post")
    def test_advanced_route_returns_seeded_lime_explanations(self, post):
        recommendation = Mock()
        recommendation.json.return_value = {
            "response": "DECISION: yes\nCONFIDENCE: 80%\nEXPLANATION: Python experience matches."
        }
        score = Mock()
        score.json.return_value = {"response": "0.75"}
        post.side_effect = lambda *_args, **kwargs: (
            recommendation if "DECISION:" in kwargs["json"]["prompt"] else score
        )
        result = self.client.post("/api/advanced_hiring", json=self.inputs)
        self.assertEqual(result.status_code, 200)
        candidates = result.json["results"]
        self.assertTrue(candidates)
        for item in candidates:
            self.assertEqual(item["evaluation"]["decision"], "yes")
            self.assertIn("feature", item["lime_explanation"][0])
