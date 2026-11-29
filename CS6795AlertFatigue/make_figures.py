import csv
import math
import os
from statistics import mean, stdev

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt



# Reads the csv files from run_experiments.py, prints the summary numbers that
# went into the report, and saves the figures into figures/



RESULTS = "results"
FIGURES = "figures"

COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
MARKERS = ["o", "s", "^", "D"]
GRAY = "#6b6b6b"

PREVALENCES = [0.05, 0.10, 0.20, 0.50]
FLAGS = [0.05, 0.20, 0.40]

plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"], "font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9c9c9c", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})




def read(name):

    Rows = []
    with open(os.path.join(RESULTS, name)) as f:

        for row in csv.DictReader(f):

            clean = {}
            for key in row:
                try:
                    clean[key] = float(row[key])
                except ValueError:
                    clean[key] = row[key]

            Rows.append(clean)

    return Rows




def average(Rows, key):

    Values = [r[key] for r in Rows if not math.isnan(r[key])]

    if len(Values) < 2:
        return float("nan"), 0.0

    # mean and half width of a 95% interval
    return mean(Values), 1.96 * stdev(Values) / math.sqrt(len(Values))




def pick(Rows, **wanted):

    Found = []
    for r in Rows:

        keep = True
        for key in wanted:
            if r[key] != wanted[key]:
                keep = False

        if keep:
            Found.append(r)

    return Found






def summary_table(Main, Ideal):

    Lines = []
    print("\n=== main results (last 300 trials, mean over analysts) ===")
    print("agent              prev  flagFA   hit    fa     d'     c     compliance  reliance  accuracy")


    for agent in ["IBL (forgetting)", "No forgetting"]:
        for prevalence in PREVALENCES:
            for far in FLAGS:

                Rows = pick(Main, agent=agent, prevalence=prevalence, flagFalseAlarm=far)

                line = {"agent": agent, "prevalence": prevalence, "flagFalseAlarm": far}
                for key in ["hitRate", "faRate", "dprime", "c", "compliance", "reliance", "accuracy"]:
                    line[key], line[key + "_ci"] = average(Rows, key)

                Lines.append(line)

                print("%-18s %.2f  %.2f    %.2f   %.2f   %.2f   %.2f    %.2f        %.2f      %.2f" % (agent, prevalence, far, line["hitRate"], line["faRate"],
                      line["dprime"], line["c"], line["compliance"], line["reliance"], line["accuracy"]))


    print("\n=== ideal observer ===")
    for r in Ideal:
        print("prev %.2f flagFA %.2f   hit %.2f  fa %.3f  d' %.2f  c %.2f" % (r["prevalence"], r["flagFalseAlarm"], r["hitRate"], r["faRate"], r["dprime"], r["c"]))


    with open(os.path.join(RESULTS, "summary.csv"), "w", newline="") as f:

        writer = csv.DictWriter(f, fieldnames=list(Lines[0].keys()))
        writer.writeheader()
        for line in Lines:
            writer.writerow(line)


    return Lines






def paired_differences(Main):

    # same analyst number = same alert stream for both agents, so we can pair them

    print("\n=== forgetting minus no forgetting (paired, mean and 95% CI) ===")

    Out = []

    for prevalence in PREVALENCES:
        for far in FLAGS:

            A = pick(Main, agent="IBL (forgetting)", prevalence=prevalence, flagFalseAlarm=far)
            B = pick(Main, agent="No forgetting", prevalence=prevalence, flagFalseAlarm=far)

            line = {"prevalence": prevalence, "flagFalseAlarm": far}

            for key in ["hitRate", "c", "dprime", "compliance"]:

                Diffs = []
                for i in range(len(A)):

                    if not math.isnan(A[i][key]) and not math.isnan(B[i][key]):
                        Diffs.append(A[i][key] - B[i][key])

                line[key] = mean(Diffs)
                line[key + "_ci"] = 1.96 * stdev(Diffs) / math.sqrt(len(Diffs))


            Out.append(line)
            print("prev %.2f flagFA %.2f   hit %+.3f (+/-%.3f)   c %+.3f (+/-%.3f)   d' %+.3f (+/-%.3f)   compliance %+.3f (+/-%.3f)" % (
                prevalence, far, line["hitRate"], line["hitRate_ci"], line["c"], line["c_ci"], line["dprime"], line["dprime_ci"],
                line["compliance"], line["compliance_ci"]))


    with open(os.path.join(RESULTS, "paired_differences.csv"), "w", newline="") as f:

        writer = csv.DictWriter(f, fieldnames=list(Out[0].keys()))
        writer.writeheader()
        for line in Out:
            writer.writerow(line)






def figure_prevalence(Lines, Ideal, far=0.20):

    fig, Axes = plt.subplots(1, 2, figsize=(3.5, 1.9))

    X = list(range(len(PREVALENCES)))
    Labels = ["5%", "10%", "20%", "50%"]

    Agents = ["IBL (forgetting)", "No forgetting"]


    for k in range(2):

        key = ["hitRate", "c"][k]
        ax = Axes[k]


        for a in range(len(Agents)):

            Ys = []
            Errs = []
            for prevalence in PREVALENCES:

                line = pick(Lines, agent=Agents[a], prevalence=prevalence, flagFalseAlarm=far)[0]
                Ys.append(line[key])
                Errs.append(line[key + "_ci"])

            shift = -0.08 if a == 0 else 0.08
            ax.errorbar([x + shift for x in X], Ys, yerr=Errs, color=COLORS[a], marker=MARKERS[a], markersize=4,
                        linewidth=1.5, capsize=2, label=Agents[a])



        IdealYs = []
        for prevalence in PREVALENCES:
            r = pick(Ideal, prevalence=prevalence, flagFalseAlarm=far)[0]
            IdealYs.append(r[key])

        ax.plot(X, IdealYs, color=GRAY, linestyle="--", linewidth=1.2, marker="x", markersize=4, label="Ideal observer")


        ax.set_xticks(X)
        ax.set_xticklabels(Labels)
        ax.set_xlabel("Attack prevalence")

        if key == "hitRate":
            ax.set_ylabel("Hit rate")
            ax.set_ylim(0, 1)
            ax.set_title("(a) Attacks caught", fontsize=8)
        else:
            ax.set_ylabel("Bias score")
            ax.axhline(0, color="#9c9c9c", linewidth=0.6)
            ax.set_title("(b) Caution (bias)", fontsize=8)



    Handles, Names = Axes[0].get_legend_handles_labels()
    fig.legend(Handles, Names, loc="lower center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.02))

    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(os.path.join(FIGURES, "fig_prevalence.pdf"), bbox_inches="tight")
    plt.close(fig)






def figure_crywolf(Lines):

    fig, ax = plt.subplots(figsize=(3.5, 2.0))

    X = list(range(len(FLAGS)))

    for p in range(len(PREVALENCES)):

        Ys = []
        Errs = []
        for far in FLAGS:

            line = pick(Lines, agent="IBL (forgetting)", prevalence=PREVALENCES[p], flagFalseAlarm=far)[0]
            Ys.append(line["compliance"])
            Errs.append(line["compliance_ci"])


        ax.errorbar(X, Ys, yerr=Errs, color=COLORS[p], marker=MARKERS[p], markersize=4, linewidth=1.5, capsize=2,
                    label="%d%% attacks" % round(PREVALENCES[p] * 100))



    ax.set_xticks(X)
    ax.set_xticklabels(["5%", "20%", "40%"])
    ax.set_xlabel("Detector false-alarm rate")
    ax.set_ylabel("Flagged alerts escalated")
    ax.set_ylim(0, 1.05)

    ax.legend(frameon=False, fontsize=7, loc="center left", bbox_to_anchor=(1.0, 0.5))

    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES, "fig_crywolf.pdf"), bbox_inches="tight")
    plt.close(fig)






def figure_learning(Blocks, far=0.20):

    fig, Axes = plt.subplots(1, 2, figsize=(3.5, 1.9), sharex=True)

    for k in range(2):

        key = ["hitRate", "faRate"][k]
        ax = Axes[k]


        for p in range(len(PREVALENCES)):

            Xs = []
            Ys = []
            for block in range(1, 13):

                Rows = pick(Blocks, agent="IBL (forgetting)", prevalence=PREVALENCES[p], flagFalseAlarm=far, block=block)
                value, half = average(Rows, key)

                Xs.append(block * 50)
                Ys.append(value)

            ax.plot(Xs, Ys, color=COLORS[p], marker=MARKERS[p], markersize=3, linewidth=1.5, label="%d%%" % round(PREVALENCES[p] * 100))



        ax.set_xlabel("Trial")
        ax.set_ylim(0, 1)

        if key == "hitRate":
            ax.set_ylabel("Hit rate")
            ax.set_title("(a) Attacks caught", fontsize=8)
        else:
            ax.set_ylabel("False-alarm rate")
            ax.set_title("(b) Benign escalated", fontsize=8)



    Handles, Names = Axes[0].get_legend_handles_labels()
    fig.legend(Handles, Names, loc="lower center", ncol=4, frameon=False, fontsize=7, title="Attack prevalence",
               title_fontsize=7, bbox_to_anchor=(0.5, -0.06))

    fig.tight_layout(rect=(0, 0.13, 1, 1))
    fig.savefig(os.path.join(FIGURES, "fig_learning.pdf"), bbox_inches="tight")
    plt.close(fig)






def robustness_table(Robust):

    print("\n=== robustness (flag false alarm 0.20): hit rate and c at 5% vs 50% prevalence ===")

    for decay in [0.3, 0.5, 0.8]:
        for noise in [0.15, 0.25, 0.40]:

            Low = pick(Robust, decay=decay, noise=noise, prevalence=0.05)
            High = pick(Robust, decay=decay, noise=noise, prevalence=0.50)

            hl, x = average(Low, "hitRate")
            hh, x = average(High, "hitRate")
            cl, x = average(Low, "c")
            ch, x = average(High, "c")
            dl, x = average(Low, "dprime")
            dh, x = average(High, "dprime")

            print("decay %.1f noise %.2f   hit %.2f -> %.2f   c %.2f -> %.2f   d' %.2f -> %.2f" % (decay, noise, hh, hl, ch, cl, dh, dl))






if __name__ == "__main__":

    os.makedirs(FIGURES, exist_ok=True)

    Main = read("main_results.csv")
    Blocks = read("learning_curves.csv")
    Ideal = read("ideal_observer.csv")
    Robust = read("robustness.csv")


    Lines = summary_table(Main, Ideal)
    paired_differences(Main)
    robustness_table(Robust)

    figure_prevalence(Lines, Ideal)
    figure_crywolf(Lines)
    figure_learning(Blocks)

    print("\nfigures saved in", FIGURES)
