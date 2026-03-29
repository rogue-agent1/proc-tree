#!/usr/bin/env python3
"""Process tree builder. Zero dependencies."""
import os, sys

def get_processes():
    procs = []
    try:
        for pid_dir in os.listdir("/proc"):
            if not pid_dir.isdigit(): continue
            try:
                with open(f"/proc/{pid_dir}/stat") as f:
                    stat = f.read().split()
                name = stat[1].strip("()")
                ppid = int(stat[3])
                procs.append({"pid": int(pid_dir), "name": name, "ppid": ppid})
            except: pass
    except:
        # macOS fallback
        import subprocess as sp
        out = sp.check_output(["ps", "-eo", "pid,ppid,comm"], text=True)
        for line in out.strip().splitlines()[1:]:
            parts = line.split(None, 2)
            if len(parts) >= 3:
                procs.append({"pid": int(parts[0]), "ppid": int(parts[1]), "name": parts[2].split("/")[-1]})
    return procs

def build_tree(procs):
    by_pid = {p["pid"]: p for p in procs}
    children = {}
    for p in procs:
        children.setdefault(p["ppid"], []).append(p["pid"])
    return by_pid, children

def print_tree(pid, by_pid, children, prefix="", is_last=True):
    node = by_pid.get(pid, {"name": "?", "pid": pid})
    connector = "└── " if is_last else "├── "
    lines = [f"{prefix}{connector}{node['name']} ({pid})"]
    child_pids = children.get(pid, [])
    for i, cpid in enumerate(child_pids):
        ext = "    " if is_last else "│   "
        lines.extend(print_tree(cpid, by_pid, children, prefix + ext, i == len(child_pids)-1))
    return lines

def find_by_name(procs, name):
    return [p for p in procs if name.lower() in p["name"].lower()]

if __name__ == "__main__":
    procs = get_processes()
    by_pid, children = build_tree(procs)
    root = 1
    for line in print_tree(root, by_pid, children, "", True)[:30]:
        print(line)
