"""Exercise the FEM CLI with a single four-node tetrahedron."""
import csv
import math
from pathlib import Path
import subprocess
import sys
import tempfile

EXE = Path(sys.argv[1]).resolve()
MESH = "4 1 0 0 1\n1 2 3 4\n0 0 0\n1 0 0\n0 1 0\n0 0 1\n"
BOUNDARIES = "2 2 1 1\n3 3 1 0\n4 4 1 0\n"
PROPERTIES = ".01 .01 .01 8.854187e-11 8.854187e-11 8.854187e-11\n"
MATERIAL = "3 1 1 4 1\n" + BOUNDARIES + "1 1 1\n" + PROPERTIES + "0\n"
TIME = "0\n1\n1e-9\n"
PULSE = "1 0 2 0 2e-9 0 2e-9"
SUMMARY = "analysis_summary.txt"
SNAPSHOT = "tempa.dat001"
BASE = {"in.dat": MESH, "sin.dat": MATERIAL, "tmate.dat": "0\n", "sina.dat.t": TIME}


def setup(directory, changes):
    directory.mkdir(parents=True)
    for filename, data in dict(BASE, **changes).items():
        if data is not None:
            (directory / filename).write_text(data)


def run(directory, *args, errors=()):
    proc = subprocess.run(
        [str(EXE), *args], cwd=str(directory), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, timeout=20
    )
    diagnostic = f"{directory.name}: exit {proc.returncode}\n{proc.stdout}{proc.stderr}"
    if errors:
        assert proc.returncode > 0, diagnostic
        for expected in errors:
            assert expected in proc.stderr, diagnostic
    else:
        assert proc.returncode == 0, diagnostic
    return proc


def check_snapshot(directory, expected):
    row = [float(field) for field in (directory / SNAPSHOT).read_text().split()]
    assert len(row) == 4 and all(
        math.isclose(actual, value, abs_tol=1e-5) for actual, value in zip(row, expected)
    ), (directory, row, expected)


def check_inputs(root):
    bad_cases = [
        ("missing_time", {"sina.dat.t": None}, ("sina.dat.t", "or sina.dat")),
        ("missing_material", {"sin.dat": None}, ("Cannot open", "sin.dat")),
        ("bad_header", {"sin.dat": "bad header\n"}, ("sin.dat:1", "header")),
        ("no_defined_material", {"sin.dat": "0 0 0 0 0\n"}, ("sin.dat:1", "header")),
        ("truncated_material", {"sin.dat": "0 1 1 4 1\n1 1 1\n"}, ("sin.dat", "material 1")),
        ("bad_material_values", {"sin.dat": MATERIAL.replace(PROPERTIES, PROPERTIES.rstrip() + " BAD\n")},
         ("sin.dat:6", "material 1")),
        ("invalid_material_id", {"sin.dat": MATERIAL.replace("1 1 1\n", "1 1 2\n")},
         ("sin.dat:5", "material 2", "elements 1..1")),
        ("malformed_pulse", {"pulse.dat": "# comment\n\n5 0 BAD\n"}, ("pulse.dat:3", "invalid pulse", "material 5")),
        ("negative_duration", {"pulse.dat": "1 0 2 -1 2e-9 0 2e-9\n"},
         ("pulse.dat:1", "material 1", "duration")),
        ("nonfinite_pulse", {"pulse.dat": PULSE.replace(" 2 ", " nan ") + "\n"}, ("pulse.dat:1", "invalid pulse")),
        ("bad_phase", {"pulse.dat": PULSE + " BAD\n"}, ("pulse.dat:1", "invalid pulse")),
        ("trailing_pulse", {"pulse.dat": PULSE + " 0 7\n"}, ("pulse.dat:1", "invalid pulse")),
        ("undefined_pulse_material", {"pulse.dat": PULSE.replace("1 ", "2 ", 1)},
         ("pulse.dat:1", "material 2", "no assigned elements or target nodes")),
        ("unmapped_pulse", {"sin.dat": MATERIAL.replace("3 1 1", "3 1 2", 1).replace(PROPERTIES, PROPERTIES * 2),
                            "pulse.dat": PULSE.replace("1 ", "2 ", 1)},
         ("pulse.dat:1", "material 2", "no assigned elements or target nodes")),
        ("pulse_no_target_nodes", {"in.dat": MESH.replace("1 2 3 4", "5 6 7 8"), "pulse.dat": PULSE},
         ("pulse.dat:1", "material 1", "no assigned elements or target nodes")),
        ("conflicting_boundary", {"sin.dat": MATERIAL.replace("3 1 1", "4 1 1", 1).replace(
            BOUNDARIES, BOUNDARIES + "2 2 1 0\n")}, ("node 2", "boundary 1 (1 V)", "boundary 4 (0 V)")),
        ("conflicting_tmate", {"tmate.dat": "2\n1 1\n1 0\n"},
         ("node 1", "tmate.dat entry 1 (material 1, 1 V)", "entry 2 (material 1, 0 V)")),
        ("conflicting_pulse", {"pulse.dat": PULSE + "\n" + PULSE.replace(" 2 ", " 3 ")},
         ("node 1", "pulse.dat:1 (material 1)", "pulse.dat:2 (material 1)")),
    ]
    for name, changes, errors in bad_cases:
        directory = root / name
        setup(directory, changes)
        run(directory, errors=errors)
        assert not (directory / SNAPSHOT).exists()
        assert not (directory / SUMMARY).exists()

    valid_cases = [
        ("no_pulse", {}, [1 / 3, 1, 0, 0]),
        ("legacy_time", {"sina.dat.t": None, "sina.dat": TIME}, [1 / 3, 1, 0, 0]),
        ("explicit_steady", {"sina.dat.t": "0\n1\n0\n"}, [1 / 3, 1, 0, 0]),
        ("negative_dt", {"sina.dat.t": "0\n1\n-1e-9\n"}, [1 / 3, 1, 0, 0]),
        ("legacy_material_4", {"sin.dat": MATERIAL.replace(PROPERTIES, ".01 .01 .01 1\n")}, [1 / 3, 1, 0, 0]),
        ("legacy_material_5", {"sin.dat": MATERIAL.replace(PROPERTIES, ".01 .01 .01 1 2\n")}, [1 / 3, 1, 0, 0]),
        ("legacy_material_no_boundaries", {"sin.dat": MATERIAL.replace(BOUNDARIES, "")}, [0, 0, 0, 0]),
        ("duplicate_boundary", {"sin.dat": MATERIAL.replace("3 1 1", "4 1 1", 1).replace(
            BOUNDARIES, BOUNDARIES + "2 2 4 1\n")}, [1 / 3, 1, 0, 0]),
        ("tmate_before_boundary", {"tmate.dat": "2\n1 4\n1 4\n"}, [4, 4, 4, 4]),
        ("pulse_before_tmate", {"tmate.dat": "1\n1 4\n", "pulse.dat": PULSE + " # phase omitted\n"}, [2, 2, 2, 2]),
        ("equal_pulses", {"pulse.dat": PULSE + "\n" + PULSE + " 0\n"}, [2, 2, 2, 2]),
        ("equal_constant_pulses", {"pulse.dat": "1 2 2 0 1 0 0\n1 2 3 0 0 0 0\n"}, [2, 2, 2, 2]),
    ]
    for name, changes, expected in valid_cases:
        directory = root / name
        setup(directory, changes)
        proc = run(directory)
        assert (directory / SUMMARY).is_file()
        check_snapshot(directory, expected)
        assert ("Steady-state solve" in proc.stdout) == (name in {"explicit_steady", "negative_dt"})
    return len(bad_cases) + len(valid_cases)


def check_outputs(root):
    count = 0
    for filename in (SUMMARY, SNAPSHOT):
        directory = root / ("blocked_" + filename)
        setup(directory, {})
        (directory / filename).mkdir()
        run(directory, errors=("Cannot open output", filename))
        count += 1
        if Path("/dev/full").exists():
            directory = root / ("full_" + filename)
            setup(directory, {})
            (directory / filename).symlink_to("/dev/full")
            run(directory, errors=("Cannot write or close output", filename))
            count += 1

    directory = root / "batch"
    setup(directory / "models" / "blocked_report", {})
    setup(directory / "models" / "blocked_snapshot", {})
    setup(directory / "models" / "valid", {"sina.dat.t": None, "sina.dat": TIME})
    blocked = (Path("output") / "blocked_report" / SUMMARY, Path("output") / "blocked_snapshot" / SNAPSHOT)
    for path in blocked:
        (directory / path).mkdir(parents=True)
    (directory / "manifest.txt").write_text("blocked_report\nvalid\nblocked_snapshot\n")
    proc = run(directory, "manifest.txt", errors=tuple(map(str, blocked)))
    assert "2 failed model(s)" in proc.stdout
    with (directory / "output" / "batch_summary.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert [row["model_name"] for row in rows] == ["valid"]
    assert rows[0]["config_file"] == "models/valid/sina.dat"
    check_snapshot(directory / "output" / "valid", [1 / 3, 1, 0, 0])
    return count + 1


with tempfile.TemporaryDirectory(prefix="cli-io-", dir=Path.cwd()) as temp:
    root = Path(temp)
    print(f"PASS: {check_inputs(root) + check_outputs(root)} FEM CLI input/output cases")
