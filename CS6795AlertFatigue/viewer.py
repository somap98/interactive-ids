import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from environment import AlertStream, payoff
from agent import IBLAgent

plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"], "font.size": 8})



# Prototype viewer: shows which memories the agent pulled up for one decision
# and how much each one counted. Good for seeing *why* the agent let an attack go.
#
# It trains one simulated analyst on a low-prevalence stream, then shows it a
# flagged alert with a common attack pattern, and plots the memories behind each option.



def describe(key):

    if key == "default":
        return "starting default"

    decision, duration, packets, size, flag, outcome = key

    short = {"low": "L", "medium": "M", "high": "H"}
    sign = "+1" if outcome > 0 else "-1"

    return "%s/%s/%s flag %s  ->  %s" % (short[duration], short[packets], short[size], flag, sign)




def train(prevalence=0.05, flagFalseAlarm=0.20, trials=300, seed=42):

    random.seed(seed)

    stream = AlertStream(prevalence, flagFalseAlarm, seed=seed)
    agent = IBLAgent()

    for t in range(trials):

        alert, isAttack = stream.next_alert()
        decision = agent.choose(alert)
        agent.learn(payoff(decision, isAttack))


    return agent, stream





def show(agent, alert, top=6, filename=os.path.join("figures", "fig_viewer.pdf")):

    random.seed(7)
    agent.time = agent.time + 1


    fig, Axes = plt.subplots(2, 1, figsize=(3.5, 3.0))

    Options = ["escalate", "dismiss"]
    Colors = ["#f47230", "#257de0"]


    for k in range(2):

        option = Options[k]
        value, Found = agent.recall(option, alert)

        Found.sort(key=lambda item: item[3], reverse=True)
        Top = Found[:top]

        print("\n", option, "blended value = %.2f" % value)
        for item in Top:
            times = 1 if item[0] == "default" else len(agent.Memory[item[0]])
            print("   p=%.2f  A=%.2f  seen %3d times   %s" % (item[3], item[1], times, describe(item[0])))



        Names = []
        Probs = []
        for item in reversed(Top):

            times = 1 if item[0] == "default" else len(agent.Memory[item[0]])
            Names.append("%s  (x%d)" % (describe(item[0]), times))
            Probs.append(item[3])


        ax = Axes[k]
        ax.barh(range(len(Probs)), Probs, color=Colors[k], height=0.6)
        ax.set_yticks(range(len(Names)))
        ax.set_yticklabels(Names, fontsize=6.5)
        ax.set_xlim(0, max(0.5, max(Probs) * 1.15))
        ax.set_title("%s   (blended value %.2f)" % (option.capitalize(), value), fontsize=8, loc="left")
        ax.tick_params(axis="x", labelsize=7)

        for spot in ["top", "right"]:
            ax.spines[spot].set_visible(False)


    Axes[1].set_xlabel("Retrieval probability")

    fig.tight_layout()
    fig.savefig(filename, bbox_inches="tight")
    plt.close(fig)





if __name__ == "__main__":

    os.makedirs("figures", exist_ok=True)

    agent, stream = train()

    # a flagged alert with the most common attack pattern in the pool:
    # long flow, many packets, small packets (mostly web, brute force and bot flows)
    alert = {"duration": "high", "packets": "high", "size": "low", "flag": "on"}

    print("alert shown to the agent:", alert)
    show(agent, alert)
