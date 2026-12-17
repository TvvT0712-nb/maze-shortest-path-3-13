import unittest
import main

class TestMaze(unittest.TestCase):
    def ans(self, s):
        return main.solve_maze(s.encode())
    def test_adjacent(self):
        self.assertEqual(self.ans("SE"), 1)
        self.assertEqual(self.ans("S\nE"), 1)
    def test_open(self):
        self.assertEqual(self.ans("S..\n...\n..E"), 4)
    def test_wall(self):
        self.assertEqual(self.ans("S#E\n..."), 4)
    def test_no_path(self):
        self.assertEqual(self.ans("S#E"), -1)
        self.assertEqual(self.ans("S..\n###\n..E"), -1)
    def test_no_wrap(self):
        # E at start of next row: must walk around, not wrap
        self.assertEqual(self.ans("..S\nE.."), 3)
    def test_corridor(self):
        self.assertEqual(self.ans("S....E"), 5)
    def test_brief_examples(self):
        self.assertEqual(self.ans("S.E\n..."), 2)

if __name__ == '__main__':
    unittest.main()
