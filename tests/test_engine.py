import tempfile
import unittest
from pathlib import Path

from mini_sql import SQLEngine


class TestMiniSQLEngine(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)

        (root / "users.csv").write_text(
            "id,name,age\n"
            "1,Aarav,19\n"
            "2,Diya,17\n"
            "3,Kabir,21\n",
            encoding="utf-8",
        )

        (root / "orders.csv").write_text(
            "id,user_id,amount\n"
            "10,1,250\n"
            "11,1,50\n"
            "12,3,500\n",
            encoding="utf-8",
        )

        self.engine = SQLEngine(root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_select(self):
        rows = self.engine.execute("SELECT name FROM users")
        self.assertEqual(
            rows,
            [{"name": "Aarav"}, {"name": "Diya"}, {"name": "Kabir"}],
        )

    def test_where(self):
        rows = self.engine.execute(
            "SELECT name FROM users WHERE age >= 18"
        )
        self.assertEqual(
            rows,
            [{"name": "Aarav"}, {"name": "Kabir"}],
        )

    def test_join(self):
        rows = self.engine.execute(
            "SELECT users.name, orders.amount "
            "FROM users JOIN orders ON users.id = orders.user_id "
            "WHERE orders.amount > 100"
        )
        self.assertEqual(
            rows,
            [{"users.name": "Aarav", "orders.amount": 250},
             {"users.name": "Kabir", "orders.amount": 500}],
        )

    def test_aliases(self):
        rows = self.engine.execute(
            "SELECT u.name AS person, o.amount AS total "
            "FROM users u JOIN orders o ON u.id = o.user_id "
            "WHERE o.amount >= 500"
        )
        self.assertEqual(rows, [{"person": "Kabir", "total": 500}])

    def test_explain(self):
        plan = self.engine.explain(
            "SELECT users.name FROM users "
            "JOIN orders ON users.id = orders.user_id "
            "WHERE orders.amount > 100"
        )
        self.assertIn("Project", plan)
        self.assertIn("Filter", plan)
        self.assertIn("HashJoin", plan)
        self.assertIn("Scan", plan)


if __name__ == "__main__":
    unittest.main()
