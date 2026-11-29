import csv
import os
import random
import sys
import time

from environment import AlertStream, payoff
from agent import IBLAgent
from measures import count_up, sdt, ideal_observer



TRIALS = 600
BLOCK = 50
LAST_PART = 300          # measures are taken on the last 300 trials (after learning)
ANALYSTS = 60

PREVALENCES = [0.05, 0.10, 0.20, 0.50]
FLAG_FALSE_ALARMS = [0.05, 0.20, 0.40]


AGENTS = {
    "IBL (forgetting)": {"decay": 0.5},
    "No forgetting": {"decay": 0.0},
}


OUT = "results"





def run_one(settings, prevalence, flagFalseAlarm, seed, trials=TRIALS):

    random.seed(seed + 7)     # agent noise

    stream = AlertStream(prevalence, flagFalseAlarm, seed=seed)
    agent = IBLAgent(**settings)


    Trials = []

    for t in range(trials):

        alert, isAttack = stream.next_alert()

        decision = agent.choose(alert)
        outcome = payoff(decision, isAttack)

        agent.learn(outcome)

        Trials.append((decision, isAttack, alert["flag"]))


    return Trials





def main_grid():

    Rows = []
    BlockRows = []

    start = time.time()


    for name in AGENTS:
        for p in range(len(PREVALENCES)):
            for f in range(len(FLAG_FALSE_ALARMS)):

                prevalence = PREVALENCES[p]
                far = FLAG_FALSE_ALARMS[f]

                for analyst in range(ANALYSTS):

                    # same seed for both agents so they see the same alert streams
                    seed = 1000 * analyst + 10 * p + f

                    Trials = run_one(AGENTS[name], prevalence, far, seed)


                    result = sdt(count_up(Trials[-LAST_PART:]))
                    result.update({"agent": name, "prevalence": prevalence, "flagFalseAlarm": far, "analyst": analyst})
                    Rows.append(result)



                    for b in range(0, TRIALS, BLOCK):

                        part = sdt(count_up(Trials[b:b + BLOCK]))
                        part.update({"agent": name, "prevalence": prevalence, "flagFalseAlarm": far, "analyst": analyst, "block": b // BLOCK + 1})
                        BlockRows.append(part)


            print(name, prevalence, "done", round(time.time() - start, 1), "s")
            sys.stdout.flush()



    save(Rows, "main_results.csv")
    save(BlockRows, "learning_curves.csv")


    Ideal = []
    for prevalence in PREVALENCES:
        for far in FLAG_FALSE_ALARMS:

            result = ideal_observer(prevalence, far)
            result.update({"prevalence": prevalence, "flagFalseAlarm": far})
            Ideal.append(result)

    save(Ideal, "ideal_observer.csv")






def robustness():

    # task 35: do the results hold when the memory settings change?

    Rows = []

    for decay in [0.3, 0.5, 0.8]:
        for noise in [0.15, 0.25, 0.40]:
            for prevalence in [0.05, 0.50]:

                for analyst in range(40):

                    seed = 500000 + 1000 * analyst + int(prevalence * 100)

                    Trials = run_one({"decay": decay, "noise": noise}, prevalence, 0.20, seed)

                    result = sdt(count_up(Trials[-LAST_PART:]))
                    result.update({"decay": decay, "noise": noise, "prevalence": prevalence, "analyst": analyst})
                    Rows.append(result)


        print("decay", decay, "done")


    save(Rows, "robustness.csv")






def save(Rows, filename):

    os.makedirs(OUT, exist_ok=True)

    Names = list(Rows[0].keys())

    with open(os.path.join(OUT, filename), "w", newline="") as f:

        writer = csv.DictWriter(f, fieldnames=Names)
        writer.writeheader()

        for row in Rows:
            writer.writerow(row)





if __name__ == "__main__":

    main_grid()
    robustness()
