"""Run every computational check of the paper and record the outputs.

Usage (from this directory):
    python -B run_all.py            # full run, as recorded in results/
    python -B run_all.py --quick    # 40 controller instances instead of 400

Each check runs single-threaded in a child process with the same Python.
A check passes if it exits with status 0; every script reports failures with
SystemExit rather than assert, so running under python -O (passed on to
the children) is equally valid.
Outputs are written to results/<name>.txt.  Requires numpy and scipy (HiGHS);
make_figure.py additionally needs matplotlib and is not run here.
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
QUICK = "--quick" in sys.argv[1:]
CHECKS = [
    ("thresholds", ["thresholds.py"]),
    ("indep_check", ["indep_check.py", "40" if QUICK else "400"]),
    ("necessity_check", ["necessity_check.py"]),
] + [("lossy_lower_bound_case%d" % i, ["lossy_lower_bound.py", str(i)]) for i in range(6)]


def main():
    env = dict(os.environ)
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[k] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    out_dir = os.path.join(HERE, "results")
    os.makedirs(out_dir, exist_ok=True)
    failed = []
    for name, args in CHECKS:
        t0 = time.time()
        flags = ["-B", "-O"] if sys.flags.optimize else ["-B"]
        proc = subprocess.run([sys.executable] + flags + args, cwd=HERE, env=env,
                              capture_output=True, text=True)
        dt = time.time() - t0
        with open(os.path.join(out_dir, name + ".txt"), "w") as fh:
            fh.write(proc.stdout)
            if proc.stderr:
                fh.write("\n[stderr]\n" + proc.stderr)
        status = "PASS" if proc.returncode == 0 else "FAIL"
        if proc.returncode != 0:
            failed.append(name)
        print("%s  %-26s  %7.1f s" % (status, name, dt), flush=True)
    if failed:
        print("FAILED: " + ", ".join(failed))
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
