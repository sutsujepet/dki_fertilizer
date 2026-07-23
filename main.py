# sicherstellen, dass dki_fertilizer das arbeitsverzeichnis ist. Sonst sind die relativen pfade falsch!

import data

def main():

    # main menu loop
    while True:
        print("─────── DKI Fertilizer ───────\n")
        print("=== Main Menu ===")
        print("[d] test loading data from sql database")

        choice = input("Select an option: ")

        match choice:
            case "d":
                print("encoding options:")
                print("[1] Label")
                print("[2] One Hot")
                e = int(input("choose encoding: "))
                data.load(data.Encoding(e))

            case _:
                print("Invalid option.")
        # end match choice
    # end while true
# end main

main()
