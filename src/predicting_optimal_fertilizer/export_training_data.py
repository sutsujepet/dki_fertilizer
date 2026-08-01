from pathlib import Path

from data import Encoding, load


def main() -> None:
    output = Path("data/raw/training_data.parquet")
    output.parent.mkdir(parents=True, exist_ok=True)

    dataframe = load(Encoding.ONE_HOT)
    dataframe.to_parquet(output, index=False)

    print(f"{len(dataframe)} Zeilen nach {output} exportiert.")


if __name__ == "__main__":
    main()