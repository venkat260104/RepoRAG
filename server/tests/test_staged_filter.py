import unittest

from server.staged_filter import StagedFilterConfig, StagedHybridRetriever


class DummyNode:
    def __init__(self, metadata):
        self.metadata = metadata


class DummyRetriever:
    def __init__(self, node):
        self.node = node
        self.calls = 0

    def retrieve(self, query):
        self.calls += 1
        self.last_query = query
        return [self.node]


class DummyIndex:
    def __init__(self, retriever):
        self.retriever = retriever

    def as_retriever(self, similarity_top_k):
        self.similarity_top_k = similarity_top_k
        return self.retriever


class StagedFilterTests(unittest.TestCase):
    def test_retries_without_metadata_constraints_when_filter_removes_all(self):
        node = DummyNode({"language": "javascript"})
        retriever = DummyRetriever(node)
        staged = StagedHybridRetriever(DummyIndex(retriever), None)

        results, metrics = staged.retrieve(
            "find implementation",
            StagedFilterConfig(
                pre_filters={"language": "python"},
                enable_post_filter=False,
                fallback_to_full_search=True,
            ),
        )

        self.assertEqual(results, [node])
        self.assertEqual(retriever.calls, 2)
        self.assertFalse(metrics.used_pre_filter)
        self.assertIsNone(metrics.estimated_recall)

    def test_does_not_retry_when_fallback_is_disabled(self):
        node = DummyNode({"language": "javascript"})
        retriever = DummyRetriever(node)
        staged = StagedHybridRetriever(DummyIndex(retriever), None)

        results, _ = staged.retrieve(
            "find implementation",
            StagedFilterConfig(
                pre_filters={"language": "python"},
                enable_post_filter=False,
                fallback_to_full_search=False,
            ),
        )

        self.assertEqual(results, [])
        self.assertEqual(retriever.calls, 1)


if __name__ == "__main__":
    unittest.main()
