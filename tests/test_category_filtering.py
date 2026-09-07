import unittest
from unittest.mock import Mock

from backuplens import BackupLens


class ImmediateRoot:
    def after(self, _delay, callback, *args):
        callback(*args)


class FakeTree:
    def __init__(self):
        self.items = []

    def get_children(self):
        return [item[2]["iid"] for item in self.items]

    def delete(self, *items):
        self.items = []

    def insert(self, parent, index, **options):
        self.items.append((parent, index, options))


class CategoryLoadingTests(unittest.TestCase):
    def test_category_filter_matches_category_and_domain_names(self):
        app = BackupLens.__new__(BackupLens)
        app.categories = {
            "Apps": ["AppDomain-calendar", "AppDomain-notes"],
            "Health Data": ["HealthDomain"],
        }
        app.total_files = 42
        app.load_request_id = 0
        app.domain_tree = FakeTree()
        app.category_search_var = Mock()
        app.category_search_var.get.return_value = "calendar"

        app._filter_categories()

        item_ids = [item[2]["iid"] for item in app.domain_tree.items]
        self.assertEqual(item_ids, ["__CAT__Apps", "AppDomain-calendar"])
        self.assertEqual(app.load_request_id, 1)

    def test_category_query_filters_to_its_domains(self):
        app = BackupLens.__new__(BackupLens)
        app.root = ImmediateRoot()
        app.categories = {"Apps": ["AppDomain-one", "AppDomain-two"]}
        app.load_request_id = 7
        app._parse_file_rows = Mock(return_value=[("parsed",)])
        app._populate_files = Mock()

        cursor = Mock()
        cursor.fetchall.return_value = [("row",)]
        app._query_manifest = lambda callback: callback(cursor)

        app._load_files("__CAT__Apps", 7)

        sql, parameters = cursor.execute.call_args.args
        self.assertIn("domain IN (?,?)", sql)
        self.assertEqual(parameters, ["AppDomain-one", "AppDomain-two"])
        app._populate_files.assert_called_once_with([("parsed",)])

    def test_stale_selection_result_does_not_replace_current_files(self):
        app = BackupLens.__new__(BackupLens)
        app.load_request_id = 2
        app._populate_files = Mock()

        app._populate_files_if_current(1, [("stale",)])
        app._populate_files_if_current(2, [("current",)])

        app._populate_files.assert_called_once_with([("current",)])


if __name__ == "__main__":
    unittest.main()
