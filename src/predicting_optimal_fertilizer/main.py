# sicherstellen, dass dki_fertilizer das arbeitsverzeichnis ist. Sonst sind die relativen pfade falsch!
import pandas as pd

import predicting_optimal_fertilizer.data as data
import predicting_optimal_fertilizer.models as models

import predicting_optimal_fertilizer.config as config

def main():

    # main menu loop
    df : pd.DataFrame

    while True:
        print("─────── DKI Fertilizer ───────\n")
        print("=== Main Menu ===")
        print("[d] load data from sql database")
        print("[v] visulize data")
        print("[t] train models")

        choice = input("Select an option: ")

        match choice:
            case "d":
                print("encoding options:")
                print("[1] Label")
                print("[2] One Hot")
                e = int(input("choose encoding: "))
                df = data.load(data.Encoding(e))

            case "v":
                #df = data.load(data.Encoding.label)
                data.visulize(df, 1000)
            case "t":
                sample = df.sample(n=1000, random_state=42)
                models.train(sample, config.models)
            case _:
                print("Invalid option.")
        # end match choice
    # end while true
# end main

if __name__ == "__main__":
    main()
