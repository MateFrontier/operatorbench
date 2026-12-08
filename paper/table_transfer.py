"""Generate v1_table_transfer.tex from transfer_pilot_v4.json."""
import json
import pathlib

PAPER = pathlib.Path(__file__).resolve().parent


def pct(x):
    return f"{x * 100:.1f}\\%"


def pts(c):
    lo, hi = c["ci"]
    return f"${c['diff'] * 100:+.1f}$ $[{lo * 100:+.1f}, {hi * 100:+.1f}]$"


def main():
    data = json.loads((PAPER / "transfer_pilot_v4.json").read_text())
    rows = []
    for split, label in (
        ("routine", "Real stores, routine (primary)"),
        ("synth", "Synthetic stores, hidden test (training check)"),
    ):
        sec = data["splits"][split]
        arms = sec["arms"]
        n = sec["tasks_every_checkpoint_ran"]
        rows.append(rf"\multicolumn{{6}}{{@{{}}l}}{{\emph{{{label}}}: {n} tasks}} \\")
        for arm, name in (("A0", "A0 base"), ("CTL", "A2 control (2 seeds)"), ("A1", "A1 OperatorBench (2 seeds)")):
            a = arms[arm]
            field = sec["field_score"]["point"][arm]
            fa = pct(a["false_alarm_rate"]) if a["false_alarm_rate"] is not None else "--"
            rows.append(
                f"\\quad {name} & {pct(a['task_rate'])} & {pct(field)} & {a['solved_runs']}/{a['graded_runs']} & "
                f"{pct(a['material_money_error_rate'])} & {fa} \\\\"
            )
        c = sec["solve_rate"]["contrasts"]
        f = sec["field_score"]["contrasts"]
        rows.append(f"\\quad A1$-$A2 & {pts(c['A1-CTL'])} & {pts(f['A1-CTL'])} & & & \\\\")
        rows.append(f"\\quad A1$-$A0 & {pts(c['A1-A0'])} & {pts(f['A1-A0'])} & & & \\\\")
        rows.append(f"\\quad A2$-$A0 & {pts(c['CTL-A0'])} & {pts(f['CTL-A0'])} & & & \\\\")
        if split == "routine":
            rows.append(r"\midrule")
    lines = [
        r"\begin{table}[!tbp]\centering\small",
        r"\caption{Training transfer pilot on dense Qwen3.6-27B with thinking enabled",
        r"(\texttt{TRANSFER\_PILOT\_V4\_REGISTRATION.md}). A1 and A2 add rank-32 LoRA adapters trained by the same",
        r"context-distilled rejection-sampling procedure for 32 optimizer steps on matched supervised tokens per step:",
        r"A1 on 121 grader-passed runs from training-range synthetic stores, A2 on 217 grader-passed runs from",
        r"non-commerce operational tasks. Every evaluation run used the neutral system prompt and submitted within 70",
        r"calls. \emph{Solved}: task-level solve rate, pooling an arm's seeds. \emph{Field score}: mean share of a",
        r"run's fields right. \emph{Money}: share of runs with a money field off by more than 1\% and more than 1.00.",
        r"\emph{False alarm}: share wrong on routine fields where the status-trusting answer equals the key.",
        r"Differences in points with 95\% two-level bootstrap intervals (tasks, then seeds).}",
        r"\label{tab:transfer}", r"\setlength{\tabcolsep}{3.8pt}", r"\begin{tabular}{@{}lrrrrr@{}}", r"\toprule",
        r"Arm & Solved & Field score & Runs solved & Money & False alarm \\", r"\midrule",
        *rows,
        r"\bottomrule", r"\end{tabular}", r"\end{table}",
    ]
    (PAPER / "v1_table_transfer.tex").write_text("\n".join(lines) + "\n")
    print("v1_table_transfer.tex written")


if __name__ == "__main__":
    main()
