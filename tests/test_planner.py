from planner import waves, conflicts
FILES = ["a.py", "b.py", "c.py", "lock.json"]

def test_independent_tasks_one_wave():
    plan, _ = waves({"t1": ["a.py"], "t2": ["b.py"]}, FILES)
    assert len(plan) == 1

def test_shared_file_split():
    plan, why = waves({"t1": ["a.py"], "t2": ["a.py"]}, FILES)
    assert len(plan) == 2 and why[("t1", "t2")] == ["a.py"]

def test_no_conflict_inside_wave():
    tasks = {"t1": ["a.py"], "t2": ["a.py", "b.py"], "t3": ["b.py"], "t4": ["c.py"]}
    g, _ = conflicts(tasks, FILES)
    plan, _ = waves(tasks, FILES)
    for w in plan:
        for t in w:
            assert not (g[t] & set(w))

def test_glob_and_hot_files():
    _, why = conflicts({"t1": ["*.json"], "t2": ["lock.json"]}, FILES, ["lock.json"])
    assert ("t1", "t2") in why

def test_max_parallel():
    plan, _ = waves({f"t{i}": [f"f{i}"] for i in range(5)}, [], max_parallel=2)
    assert [len(w) for w in plan] == [2, 2, 1]
