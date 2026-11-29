import csv
import os
import random



# The alert stream the simulated analyst sees.
#
# Every alert is a real network flow from CIC-IDS2017 (see prepare_data.py).
# The analyst gets 4 cues:
#   duration - how long the flow lasted        ("low", "medium", "high")
#   packets  - how many packets were sent      ("low", "medium", "high")
#   size     - average packet size             ("low", "medium", "high")
#   flag     - if the automated detector flagged it ("on", "off")
#
# The flag is simulated so we can control how often it gives false alarms.



POOL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "alert_pool.csv")




def load_pool(path=POOL_FILE):

    Attacks = []
    Benign = []

    with open(path) as f:

        reader = csv.DictReader(f)

        for row in reader:

            alert = {"duration": row["duration"], "packets": row["packets"], "size": row["size"], "family": row["family"]}

            if row["isAttack"] == "1":
                Attacks.append(alert)
            else:
                Benign.append(alert)


    return Attacks, Benign



ATTACKS, BENIGN = load_pool()





class AlertStream:

    def __init__(self, prevalence, flagFalseAlarm, flagHit=0.85, seed=None):

        # prevalence = how often an alert is actually an attack
        # flagFalseAlarm = chance the detector flags a benign alert
        # flagHit = chance the detector flags a real attack

        self.prevalence = prevalence
        self.flagFalseAlarm = flagFalseAlarm
        self.flagHit = flagHit

        # its own random generator so two agents can get the exact same alerts
        self.rng = random.Random(seed)




    def next_alert(self):

        isAttack = self.rng.random() < self.prevalence


        if isAttack:
            flow = self.rng.choice(ATTACKS)
            flagChance = self.flagHit
        else:
            flow = self.rng.choice(BENIGN)
            flagChance = self.flagFalseAlarm



        alert = dict(flow)

        if self.rng.random() < flagChance:
            alert["flag"] = "on"
        else:
            alert["flag"] = "off"


        return alert, isAttack





def payoff(decision, isAttack):

    # +1 for a correct call, -1 for a wrong one
    # (catch an attack, or let a benign alert go)

    if decision == "escalate" and isAttack:
        return 1
    if decision == "dismiss" and not isAttack:
        return 1

    return -1
