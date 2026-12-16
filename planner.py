"""Plan parallel coding-agent work so agents in separate sandboxes don't produce conflicting PRs.

Each task lists the files it is expected to touch (from a quick planning pass). Tasks that
share a file, or a file that imports a shared file they change, conflict. We colour the
conflict graph greedily into waves: tasks in the same wave can run in parallel safely.
"""
from collections import defaultdict
from fnmatch import fnmatch


def expand(task_files, repo_files):
    out = set()
    for pat in task_files:
        out |= {f for f in repo_files if fnmatch(f, pat)} or {pat}
    return out


def conflicts(tasks, repo_files, hot_files=()):
    """Return {task: set(conflicting tasks)} and the reason for each pair."""
    touched = {t: expand(fs, repo_files) for t, fs in tasks.items()}
    graph, why = defaultdict(set), {}
    names = sorted(tasks)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            shared = touched[a] & touched[b]
            hot = {h for h in hot_files if any(fnmatch(f, h) for f in touched[a]) and any(fnmatch(f, h) for f in touched[b])}
            if shared or hot:
                graph[a].add(b); graph[b].add(a)
                why[(a, b)] = sorted(shared | hot)
    return graph, why


def waves(tasks, repo_files, hot_files=(), max_parallel=None):
    graph, why = conflicts(tasks, repo_files, hot_files)
    order = sorted(tasks, key=lambda t: (-len(graph[t]), t))  # most-constrained first
    plan = []
    for t in order:
        for w in plan:
            if not (graph[t] & set(w)) and (max_parallel is None or len(w) < max_parallel):
                w.append(t); break
        else:
            plan.append([t])
    return plan, why
