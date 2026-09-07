import threading
import unittest
from concurrent.futures import ThreadPoolExecutor


class BackupWorkerTests(unittest.TestCase):
    def test_single_worker_preserves_thread_affinity(self):
        with ThreadPoolExecutor(max_workers=1) as worker:
            first_thread = worker.submit(threading.get_ident).result()
            second_thread = worker.submit(threading.get_ident).result()

        self.assertEqual(first_thread, second_thread)
        self.assertNotEqual(first_thread, threading.get_ident())


if __name__ == "__main__":
    unittest.main()
