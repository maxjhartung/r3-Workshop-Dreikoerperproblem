"""Markiert alle Jobs, die mit einem fehlerhaften Commit von threebody-sim gerechnet
haben, und alles, was darauf aufbaut.

    python3 mark_bug.py <commit-id> bug/<name>
    r3 rebuild-index && r3 find -t bug/<name> -l
"""
import os
import sys

import r3

repo = r3.Repository(os.environ["R3_REPOSITORY"])
bad_commit, tag = sys.argv[1], sys.argv[2]


def uses_bad_code(job):
    return any(isinstance(d, r3.GitDependency) and d.commit.startswith(bad_commit)
               for d in job.dependencies)


marked = set()
for job in filter(uses_bad_code, repo.jobs()):
    for j in [job, *repo.find_dependents(job, recursive=True)]:
        if j.id in marked:
            continue
        marked.add(j.id)
        if tag not in j.metadata.get("tags", []):
            j.metadata.setdefault("tags", []).append(tag)
            j.save_metadata()
        print(f"markiert: {j.id}  {j.metadata['path']}")
print(f"{len(marked)} Jobs markiert. Jetzt: r3 rebuild-index")
