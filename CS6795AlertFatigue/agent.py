import math
import random



# Instance-Based Learning agent (Gonzalez, Lerch and Lebiere 2003)
#
# Each instance = (situation, decision, outcome) + every time it happened.
# To decide, the agent looks at all the instances for "escalate" and all the
# instances for "dismiss", weighs each one by how active it is in memory,
# and picks the option with the higher blended value.
#
# decay = 0 means the agent never forgets (only how often something happened matters)



CUES = ["duration", "packets", "size", "flag"]
OPTIONS = ["escalate", "dismiss"]

LEVEL = {"low": 0, "medium": 1, "high": 2}




class IBLAgent:

    def __init__(self, decay=0.5, noise=0.25, mismatch=1.0, default=2.0):

        self.decay = decay
        self.noise = noise
        self.mismatch = mismatch
        self.temperature = noise * math.sqrt(2)

        self.default = default
        self.time = 0

        # Memory[key] = list of times this instance happened
        # key = (decision, duration, packets, size, flag, outcome)
        self.Memory = {}

        self.lastKey = None



    def similarity(self, cue, a, b):

        if a == b:
            return 1.0

        # low / medium / high cues get half credit for being one step away
        if cue != "flag":

            gap = abs(LEVEL[a] - LEVEL[b])
            return 1.0 - gap / 2.0

        return 0.0




    def base_level(self, Times):

        if self.decay == 0:
            return math.log(len(Times))


        total = 0.0
        for when in Times:

            ago = self.time - when
            total = total + ago ** (-self.decay)

        return math.log(total)




    def make_noise(self):

        u = random.random()

        while u == 0 or u == 1:
            u = random.random()

        return self.noise * math.log((1 - u) / u)





    def recall(self, option, alert):

        # returns the blended value plus the list of instances that went into it
        # (the list is what the viewer uses)

        Found = []


        # the default instance - a made up "good" memory at time 0 so the
        # agent tries both options at the start. it matches every situation
        A = self.base_level([0]) + self.make_noise()
        Found.append(["default", A, self.default])



        for key in self.Memory:

            if key[0] != option:
                continue

            situation = key[1:5]
            outcome = key[5]

            penalty = 0.0
            for i in range(len(CUES)):

                cue = CUES[i]
                sim = self.similarity(cue, situation[i], alert[cue])
                penalty = penalty + self.mismatch * (sim - 1.0)



            A = self.base_level(self.Memory[key]) + penalty + self.make_noise()

            Found.append([key, A, outcome])





        # turn activations into retrieval probabilities
        biggest = max(item[1] for item in Found)

        weights = []
        for item in Found:
            weights.append(math.exp((item[1] - biggest) / self.temperature))

        total = sum(weights)


        value = 0.0
        for i in range(len(Found)):

            prob = weights[i] / total
            Found[i].append(prob)

            value = value + prob * Found[i][2]



        return value, Found






    def choose(self, alert):

        self.time = self.time + 1

        Values = {}
        for option in OPTIONS:

            value, Found = self.recall(option, alert)
            Values[option] = value



        if Values["escalate"] > Values["dismiss"]:
            decision = "escalate"
        elif Values["escalate"] < Values["dismiss"]:
            decision = "dismiss"
        else:
            decision = random.choice(OPTIONS)


        self.lastAlert = alert
        self.lastDecision = decision

        return decision





    def learn(self, outcome):

        alert = self.lastAlert

        key = (self.lastDecision, alert["duration"], alert["packets"], alert["size"], alert["flag"], outcome)

        if key not in self.Memory:
            self.Memory[key] = []

        self.Memory[key].append(self.time)
