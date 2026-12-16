import json
from planner import waves
job = json.load(open("data/job.json"))
plan, why = waves(job["tasks"], job["repo_files"], job["hot_files"], max_parallel=4)
print("Predicted conflicts if all 7 agents ran at once:")
for (a, b), files in sorted(why.items()):
    print(f"  {a} x {b}: {', '.join(files)}")
print("\nSafe plan:")
for i, w in enumerate(plan, 1):
    print(f"  Wave {i}: {', '.join(sorted(w))}")
print(f"\n{len(job['tasks'])} tasks in {len(plan)} waves, 0 predicted merge conflicts inside a wave")
