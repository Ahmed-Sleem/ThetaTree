"""Q: Does the v4 label checker accept a correct conversation and refuse each kind of error? (offline)"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_r_v4 as C  # noqa: E402

N = 4
GOOD = [
    [5],                # step 0
    [5, 3],             # step 1: message 0 unchanged
    [2, 3, 7],          # step 2: message 0 goes down 5 -> 2
    [2, 9, 7, 6],       # step 3: message 1 up 3 -> 9
]
CHANGES_GOOD = [
    ("0", "0", "", "5", "ARRIVAL", ""),
    ("1", "1", "", "3", "ARRIVAL", ""),
    ("2", "0", "5", "2", "DOWN_NOT_NEEDED", ""),
    ("2", "2", "", "7", "ARRIVAL", ""),
    ("3", "1", "3", "9", "UP_NEEDED_BY_NEXT", ""),
    ("3", "3", "", "6", "ARRIVAL", ""),
]


def write(root, scores, changes, sample="conv-x"):
    lab = Path(root) / "datasets" / "thetatree-locomo-r-v4" / "labels"
    lab.mkdir(parents=True, exist_ok=True)
    (lab / f"{sample}_scores.txt").write_text(
        "\n".join(f"{t}\t{' '.join(map(str, v))}" for t, v in enumerate(scores)) + "\n", encoding="utf-8")
    with open(lab / f"{sample}_changes.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["step", "message_index", "old_r", "new_r", "code", "note"])
        w.writerows(changes)


def run(tmp_path, scores, changes, n=N):
    write(tmp_path, scores, changes)
    return C.check("conv-x", root=tmp_path, n=n)


def test_correct_labels_pass(tmp_path):
    errors, stats, rows = run(tmp_path, GOOD, CHANGES_GOOD)
    assert errors == []
    assert len(rows) == N * (N + 1) // 2


def test_missing_change_row_is_refused(tmp_path):
    errors, _, _ = run(tmp_path, GOOD, CHANGES_GOOD[:-1])
    assert any("missing changes row" in e for e in errors)


def test_wrong_direction_code_is_refused(tmp_path):
    bad = list(CHANGES_GOOD)
    bad[2] = ("2", "0", "5", "2", "UP_NEEDED_BY_NEXT", "")
    errors, _, _ = run(tmp_path, GOOD, bad)
    assert any("did not go up" in e for e in errors)


def test_value_out_of_range_is_refused(tmp_path):
    scores = [list(v) for v in GOOD]
    scores[1] = [5, 11]
    errors, _, _ = run(tmp_path, scores, CHANGES_GOOD)
    assert any("outside 0..10" in e for e in errors)


def test_wrong_number_of_values_is_refused(tmp_path):
    scores = [list(v) for v in GOOD]
    scores[2] = [2, 3]
    errors, _, _ = run(tmp_path, scores, CHANGES_GOOD)
    assert any("expected 3" in e for e in errors)


def test_other_needs_note_and_notes_are_short(tmp_path):
    bad = list(CHANGES_GOOD)
    bad[2] = ("2", "0", "5", "2", "OTHER", "")
    errors, _, _ = run(tmp_path, GOOD, bad)
    assert any("OTHER needs a note" in e for e in errors)
    bad[2] = ("2", "0", "5", "2", "OTHER", " ".join(["w"] * 11))
    errors, _, _ = run(tmp_path, GOOD, bad)
    assert any("longer than 10 words" in e for e in errors)


def test_change_must_be_earlier_message(tmp_path):
    bad = list(CHANGES_GOOD)
    bad.append(("1", "1", "3", "4", "OTHER", "x"))
    errors, _, _ = run(tmp_path, GOOD, bad)
    assert any("did not change" in e or "EARLIER" in e for e in errors)


def test_write_gz_format(tmp_path):
    _, _, rows = run(tmp_path, GOOD, CHANGES_GOOD)
    path = C.write_gz("conv-x", rows, root=tmp_path)
    import gzip
    with gzip.open(path, "rt") as fh:
        got = list(csv.reader(fh))
    assert got[0] == ["step", "message_index", "r_level"]
    assert len(got) - 1 == N * (N + 1) // 2
