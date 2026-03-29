from proc_tree import get_processes, build_tree, find_by_name
procs = get_processes()
assert len(procs) > 0
by_pid, children = build_tree(procs)
assert len(by_pid) > 0
found = find_by_name(procs, "python")
assert len(found) > 0
print("Proc tree tests passed")