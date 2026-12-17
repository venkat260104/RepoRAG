import unittest

from pydantic import ValidationError

from server.main import CloneAndChunkRequest, RepoRequest, app


class RepositoryUrlValidationTests(unittest.TestCase):
    def test_accepts_public_github_repository_urls(self):
        for request_model in (RepoRequest, CloneAndChunkRequest):
            with self.subTest(request_model=request_model.__name__):
                request = request_model(
                    repo_url="https://github.com/octocat/Hello-World.git"
                )
                self.assertEqual(request.repo_url.host, "github.com")

    def test_rejects_non_github_or_non_https_urls(self):
        invalid_urls = (
            "http://github.com/octocat/Hello-World",
            "https://github.com.evil.example/octocat/Hello-World",
            "https://example.com/octocat/Hello-World",
            "https://github.com/octocat/Hello-World/tree/main",
        )
        for request_model in (RepoRequest, CloneAndChunkRequest):
            for url in invalid_urls:
                with self.subTest(request_model=request_model.__name__, url=url):
                    with self.assertRaises(ValidationError):
                        request_model(repo_url=url)

    def test_rejects_credentials_and_query_parameters(self):
        invalid_urls = (
            "https://user:password@github.com/octocat/Hello-World",
            "https://github.com/octocat/Hello-World?token=example",
        )
        for request_model in (RepoRequest, CloneAndChunkRequest):
            for url in invalid_urls:
                with self.subTest(request_model=request_model.__name__, url=url):
                    with self.assertRaises(ValidationError):
                        request_model(repo_url=url)

    def test_health_route_is_registered_once(self):
        health_routes = [
            route for route in app.routes
            if getattr(route, "path", None) == "/health"
        ]
        self.assertEqual(len(health_routes), 1)


if __name__ == "__main__":
    unittest.main()
