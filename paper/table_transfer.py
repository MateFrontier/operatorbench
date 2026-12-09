"""Generate v1_table_transfer.tex from transfer_pilot_v6.json, transfer_pilot_v5.json, and transfer_pilot_v4.json."""
import json
import pathlib

PAPER = pathlib.Path(__file__).resolve().parent


def pct(x):
    return f"{x * 100:.1f}\\%" if x is not None else "--"


def dol(x):
    return f"\\${x:,.0f}" if x is not None else "--"


def pts(c):
    lo, hi = c["ci"]
    return f"${c['diff'] * 100:+.1f}$ $[{lo * 100:+.1f}, {hi * 100:+.1f}]$"


def main():
    v6 = json.loads((PAPER / "transfer_pilot_v6.json").read_text())["subsets"]["pooled_all_out_of_merchant"]
    v5 = json.loads((PAPER / "transfer_pilot_v5.json").read_text())["held_out_real"]
    v4 = json.loads((PAPER / "transfer_pilot_v4.json").read_text())

    rows = []
    # Panel 1: v6 2-fold out-of-merchant evaluation across all 105 Routine real stores
    n6 = v6["tasks"]
    rows.append(
        rf"\multicolumn{{7}}{{@{{}}l}}{{\emph{{All routine real stores, 2-fold out-of-merchant (v6)}}: {n6} stores, 945 runs (overlap $= 0$)}} \\"
    )
    for arm, name in (
        ("A0", "A0 base"),
        ("CTL", "A2 control, r64 (2 seeds)"),
        ("A1S", "A1-Synth on-policy (2 seeds)"),
        ("SIMREAL", "A1-Sim+Real on-policy (2 seeds)"),
        ("A1R_SFT", "A1-Real 397B SFT, r64 (2 folds)"),
        ("A1R", "A1-Real 397B+DPO, r64 (2 folds)"),
    ):
        a = v6["arms"][arm]
        fld = v6["field_score"]["point"][arm]
        rows.append(
            f"\\quad {name} & {pct(a['task_rate'])} & {pct(fld)} & {a['solved_runs']}/{a['graded_runs']} & "
            f"{pct(a['material_money_error_rate'])} & {dol(a['median_dollar_error_failed'])} & {pct(a['false_alarm_rate'])} \\\\"
        )
    c6 = v6["solve_rate"]["contrasts"]
    f6 = v6["field_score"]["contrasts"]
    for key, label in (
        ("A1S-CTL", r"A1-Synth$-$A2"),
        ("A1S-A0", r"A1-Synth$-$A0"),
        ("SIMREAL-CTL", r"A1-Sim+Real$-$A2"),
        ("SIMREAL-A0", r"A1-Sim+Real$-$A0"),
        ("A1R-CTL", r"A1-Real (397B+DPO)$-$A2"),
    ):
        rows.append(f"\\quad {label} & {pts(c6[key])} & {pts(f6[key])} & & & & \\\\")

    rows.append(r"\midrule")
    # Panel 2: v5 held-out Fold B 4-arm equal-compute on-policy comparison (2 trials/checkpoint)
    n5 = v5["held_out_tasks_evaluated"]
    rows.append(
        rf"\multicolumn{{7}}{{@{{}}l}}{{\emph{{Held-out real merchants, equal-compute on-policy (v5)}}: {n5} stores, 2 trials/ckpt (686 runs)}} \\"
    )
    for arm, name in (
        ("A0", "A0 base"),
        ("CTL", "A2 control (2 seeds)"),
        ("A1S", "A1-Synth on-policy SFT (2 seeds)"),
        ("A1R", "A1-Real on-policy SFT (2 seeds)"),
    ):
        a = v5["arms"][arm]
        fld = v5["field_score"]["point"][arm]
        rows.append(
            f"\\quad {name} & {pct(a['task_rate'])} & {pct(fld)} & {a['solved_runs']}/{a['graded_runs']} & "
            f"{pct(a['material_money_error_rate'])} & {dol(a['median_dollar_error_failed'])} & {pct(a['false_alarm_rate'])} \\\\"
        )
    c5 = v5["solve_rate"]["contrasts"]
    f5 = v5["field_score"]["contrasts"]
    for key, label in (
        ("A1R-CTL", r"A1-Real$-$A2"),
        ("A1R-A0", r"A1-Real$-$A0"),
    ):
        rows.append(f"\\quad {label} & {pts(c5[key])} & {pts(f5[key])} & & & & \\\\")

    rows.append(r"\midrule")
    # Panel 3: v4 synthetic hidden-test training check
    sec = v4["splits"]["synth"]
    arms = sec["arms"]
    n = sec["tasks_every_checkpoint_ran"]
    rows.append(rf"\multicolumn{{7}}{{@{{}}l}}{{\emph{{Synthetic stores, hidden test (v4 training check)}}: {n} tasks, 1 trial/ckpt}} \\")
    for arm, name in (("A0", "A0 base"), ("CTL", "A2 control (2 seeds)"), ("A1", "A1-Synth on-policy SFT (2 seeds)")):
        a = arms[arm]
        fld = sec["field_score"]["point"][arm]
        rows.append(
            f"\\quad {name} & {pct(a['task_rate'])} & {pct(fld)} & {a['solved_runs']}/{a['graded_runs']} & "
            f"{pct(a['material_money_error_rate'])} & -- & -- \\\\"
        )
    c4 = sec["solve_rate"]["contrasts"]
    f4 = sec["field_score"]["contrasts"]
    rows.append(f"\\quad A1-Synth$-$A2 & {pts(c4['A1-CTL'])} & {pts(f4['A1-CTL'])} & & & & \\\\")
    rows.append(f"\\quad A1-Synth$-$A0 & {pts(c4['A1-A0'])} & {pts(f4['A1-A0'])} & & & & \\\\")

    lines = [
        r"\begin{table*}[!tbp]\centering\small",
        r"\caption{Post-training transfer experiments on dense Qwen3.6-27B with thinking enabled",
        r"(\texttt{TRANSFER\_PILOT\_V4}, \texttt{V5}, \texttt{V6}). Every evaluation run uses the neutral system prompt",
        r"under blind checkpoint codes with zero train/test merchant overlap (\texttt{merchant\_id} overlap $= 0$).",
        r"\emph{Top (v6)}: 2-fold out-of-merchant evaluation across all 105 routine real stores comparing on-policy",
        r"synthetic SFT (\textbf{A1-Synth}, rank 32), gentle on-policy real-store adaptation from A1-Synth",
        r"(\textbf{A1-Sim+Real}, 53 and 47 solved real tasks per fold), and off-policy 397B-teacher SFT and SFT+DPO",
        r"(\textbf{A1-Real}, rank 64) against base (\textbf{A0}) and equal-compute non-commerce control (\textbf{A2}).",
        r"\emph{Middle (v5)}: equal-compute on-policy four-arm comparison on 49 held-out real merchants (2 trials per",
        r"checkpoint). \emph{Bottom (v4)}: synthetic hidden-test training check. Differences in points with 95\%",
        r"two-level bootstrap intervals (tasks, then seeds).}",
        r"\label{tab:transfer}", r"\footnotesize\setlength{\tabcolsep}{2.8pt}", r"\begin{tabular}{@{}lrrrrrr@{}}", r"\toprule",
        r"Arm & Solved & Field score & Runs solved & Money & Med.\ \$ err & False alarm \\", r"\midrule",
        *rows,
        r"\bottomrule", r"\end{tabular}", r"\end{table*}",
    ]
    (PAPER / "v1_table_transfer.tex").write_text("\n".join(lines) + "\n")
    print("v1_table_transfer.tex written")


if __name__ == "__main__":
    main()
