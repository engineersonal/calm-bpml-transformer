import argparse

from app.logger import setup_logger
from app.excel_reader import ExcelReader
from app.transformer import HierarchyTransformer
from app.writer import ExcelWriter
from app.config import Config


def parse_args():
    parser = argparse.ArgumentParser(
        description="Transform Customer BPML Excel into SAP Cloud ALM Process Hierarchy Template"
    )

    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to customer Excel file"
    )

    parser.add_argument(
        "--output", "-o",
        default="output/CALM_Transformed_Output.xlsx",
        help="Output Excel file path"
    )

    parser.add_argument(
        "--split-long-titles",
        action="store_true",
        help="Split titles longer than 255 chars into multiple rows with sequential hierarchy numbers (e.g. 1.1.1.1.20, 1.1.1.1.21). Omit to use previous behavior (one row per path)."
    )

    return parser.parse_args()


def main():

    args = parse_args()

    logger = setup_logger()
    logger.info("Starting BPML → CALM transformation")

    reader = ExcelReader(
        args.input,
        Config.LEVEL_COLUMNS
    )

    df = reader.load()

    logger.info(f"Rows loaded: {len(df)}")

    transformer = HierarchyTransformer(
        logger,
        split_long_titles=args.split_long_titles,
        title_max_length=Config.TITLE_MAX_LENGTH,
    )
    result_df = transformer.transform(df)

    logger.info(f"Hierarchy nodes generated: {len(result_df)}")

    writer = ExcelWriter(args.output)
    writer.save(result_df)

    logger.info(f"Output written to: {args.output}")


if __name__ == "__main__":
    main()