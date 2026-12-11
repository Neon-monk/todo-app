import unittest

from main import Task, find_task

class TestFindTask(unittest.TestCase):
    def test_matches_case_and_surrounding_spaces(self):
        task = Task(name="Buy Milk", weekday="Monday")

        found = find_task([task], "  BUY MILK ")

        self.assertIs(found, task)