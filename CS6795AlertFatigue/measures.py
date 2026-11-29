from statistics import NormalDist

from environment import ATTACKS, BENIGN



z = NormalDist().inv_cdf




def count_up(Trials):

    # Trials = list of (decision, isAttack, flag)

    counts = {"hit": 0, "miss": 0, "fa": 0, "cr": 0, "flagOn": 0, "flagOnEscalate": 0, "flagOff": 0, "flagOffDismiss": 0}


    for decision, isAttack, flag in Trials:

        if isAttack and decision == "escalate":
            counts["hit"] += 1
        elif isAttack:
            counts["miss"] += 1
        elif decision == "escalate":
            counts["fa"] += 1
        else:
            counts["cr"] += 1


        if flag == "on":
            counts["flagOn"] += 1
            if decision == "escalate":
                counts["flagOnEscalate"] += 1
        else:
            counts["flagOff"] += 1
            if decision == "dismiss":
                counts["flagOffDismiss"] += 1


    return counts





def sdt(counts):

    # log-linear correction (Hautus 1995) so we never get a rate of exactly 0 or 1

    attacks = counts["hit"] + counts["miss"]
    benign = counts["fa"] + counts["cr"]

    hitRate = (counts["hit"] + 0.5) / (attacks + 1)
    faRate = (counts["fa"] + 0.5) / (benign + 1)


    dprime = z(hitRate) - z(faRate)
    c = -(z(hitRate) + z(faRate)) / 2


    result = {}
    result["hitRate"] = counts["hit"] / attacks if attacks > 0 else float("nan")
    result["faRate"] = counts["fa"] / benign if benign > 0 else float("nan")
    result["dprime"] = dprime
    result["c"] = c
    result["compliance"] = counts["flagOnEscalate"] / counts["flagOn"] if counts["flagOn"] > 0 else float("nan")
    result["reliance"] = counts["flagOffDismiss"] / counts["flagOff"] if counts["flagOff"] > 0 else float("nan")
    result["accuracy"] = (counts["hit"] + counts["cr"]) / (attacks + benign)

    return result






def ideal_observer(prevalence, flagFalseAlarm, flagHit=0.85):

    # an agent that knows the real odds of every cue combination (counted from
    # the alert pool) and escalates whenever an attack is more likely than not.
    # used as a yardstick for the IBL agents


    attackCounts = {}
    benignCounts = {}

    for flow in ATTACKS:
        key = (flow["duration"], flow["packets"], flow["size"])
        attackCounts[key] = attackCounts.get(key, 0) + 1

    for flow in BENIGN:
        key = (flow["duration"], flow["packets"], flow["size"])
        benignCounts[key] = benignCounts.get(key, 0) + 1



    hitRate = 0.0
    faRate = 0.0

    Keys = sorted(set(attackCounts) | set(benignCounts))

    for key in Keys:
        for flag in ["on", "off"]:


            pAttack = attackCounts.get(key, 0) / len(ATTACKS)
            pBenign = benignCounts.get(key, 0) / len(BENIGN)

            if flag == "on":
                pAttack = pAttack * flagHit
                pBenign = pBenign * flagFalseAlarm
            else:
                pAttack = pAttack * (1 - flagHit)
                pBenign = pBenign * (1 - flagFalseAlarm)



            if prevalence * pAttack > (1 - prevalence) * pBenign:

                hitRate = hitRate + pAttack
                faRate = faRate + pBenign



    result = {}
    result["hitRate"] = hitRate
    result["faRate"] = faRate

    # keep the rates off 0 and 1 so z() works
    h = min(max(hitRate, 0.001), 0.999)
    f = min(max(faRate, 0.001), 0.999)

    result["dprime"] = z(h) - z(f)
    result["c"] = -(z(h) + z(f)) / 2

    return result
