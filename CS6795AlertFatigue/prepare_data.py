import os
import sys
import pandas as pd



# Builds the alert pool the simulation pulls from.
#
# It reads the CIC-IDS2017 parquet files (same ones from my CSE 6242 project),
# samples benign flows and attack flows, and turns 3 flow features into
# "low / medium / high" cues that a human analyst could actually read off an alert:
#
#   duration  <- Flow Duration
#   packets   <- Total Fwd Packets
#   size      <- Avg Packet Size
#
# The cut points are the 1/3 and 2/3 quantiles of benign traffic, so for normal
# traffic each level shows up about a third of the time.
#
# usage:  python prepare_data.py path/to/data/folder



FILES = [
    "Benign-Monday-no-metadata.parquet",
    "Bruteforce-Tuesday-no-metadata.parquet",
    "DoS-Wednesday-no-metadata.parquet",
    "WebAttacks-Thursday-no-metadata.parquet",
    "Infiltration-Thursday-no-metadata.parquet",
    "Botnet-Friday-no-metadata.parquet",
    "Portscan-Friday-no-metadata.parquet",
    "DDoS-Friday-no-metadata.parquet",
]


FEATURES = {"duration": "Flow Duration", "packets": "Total Fwd Packets", "size": "Avg Packet Size"}

PER_FAMILY = 1400        # attack flows kept per attack family
BENIGN = 8400            # benign flows kept (same total as the attacks)

LEVELS = ["low", "medium", "high"]




def family_of(label):

    if label == "Benign":
        return "Benign"

    if label.startswith("Web Attack"):
        return "Web"
    if label.startswith("DoS"):
        return "DoS"
    if label in ["FTP-Patator", "SSH-Patator"]:
        return "BruteForce"
    if label in ["DDoS", "PortScan", "Bot"]:
        return label


    # Infiltration (36 flows) and Heartbleed (11 flows) are too rare to sample fairly
    return None






def main(dataFolder):

    Frames = []

    for name in FILES:

        path = os.path.join(dataFolder, name)
        df = pd.read_parquet(path, columns=list(FEATURES.values()) + ["Label"])

        Frames.append(df)
        print("loaded", name, len(df))


    df = pd.concat(Frames, ignore_index=True)

    df["Label"] = df["Label"].astype(str).str.strip()
    df["family"] = df["Label"].apply(family_of)
    df = df[df["family"].notna()]




    Parts = []

    for family, group in df.groupby("family"):

        if family == "Benign":
            take = BENIGN
        else:
            take = min(PER_FAMILY, len(group))

        Parts.append(group.sample(take, random_state=6795))


    pool = pd.concat(Parts, ignore_index=True)





    benign = df[df["family"] == "Benign"]

    for cue in FEATURES:

        column = FEATURES[cue]

        low = benign[column].quantile(1 / 3)
        high = benign[column].quantile(2 / 3)

        print(cue, "cut points:", low, high)


        Values = []
        for number in pool[column]:

            if number < low:
                Values.append("low")
            elif number < high:
                Values.append("medium")
            else:
                Values.append("high")

        pool[cue] = Values




    pool["isAttack"] = (pool["family"] != "Benign").astype(int)

    os.makedirs("data", exist_ok=True)
    pool[["family", "Label", "isAttack", "duration", "packets", "size"]].to_csv("data/alert_pool.csv", index=False)


    print("saved data/alert_pool.csv with", len(pool), "alerts")
    print(pool["family"].value_counts())





if __name__ == "__main__":

    if len(sys.argv) > 1:
        main(sys.argv[1])
    else:
        main("data")
