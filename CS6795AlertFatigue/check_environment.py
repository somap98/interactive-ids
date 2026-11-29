from environment import AlertStream



# Quick check that the alert stream does what the settings say:
# the share of attacks should match the prevalence, and the flag should
# come on at the hit rate for attacks and at the false-alarm rate for benign alerts.



def check(prevalence, flagFalseAlarm, n=200000):

    stream = AlertStream(prevalence, flagFalseAlarm, seed=1)

    attacks = 0
    flaggedAttacks = 0
    flaggedBenign = 0


    for i in range(n):

        alert, isAttack = stream.next_alert()

        if isAttack:
            attacks += 1
            if alert["flag"] == "on":
                flaggedAttacks += 1
        else:
            if alert["flag"] == "on":
                flaggedBenign += 1



    seenPrevalence = attacks / n
    seenHit = flaggedAttacks / attacks
    seenFalseAlarm = flaggedBenign / (n - attacks)

    ok = abs(seenPrevalence - prevalence) < 0.005 and abs(seenHit - 0.85) < 0.01 and abs(seenFalseAlarm - flagFalseAlarm) < 0.005

    print("prevalence %.2f -> %.3f   flag hit 0.85 -> %.3f   flag false alarm %.2f -> %.3f   %s" % (
        prevalence, seenPrevalence, seenHit, flagFalseAlarm, seenFalseAlarm, "OK" if ok else "CHECK THIS"))

    return ok





if __name__ == "__main__":

    allGood = True

    for prevalence in [0.05, 0.10, 0.20, 0.50]:
        for far in [0.05, 0.20, 0.40]:

            if not check(prevalence, far):
                allGood = False


    print("all good" if allGood else "something is off")
