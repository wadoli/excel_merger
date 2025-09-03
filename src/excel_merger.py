#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel Sheet Merger

A command-line utility that merges worksheets from multiple Excel files into a single output Excel file,
maintaining column consistency and tracking source information.

Author: Oliver Waddell with a lot of help from Claude Sonnet 3.7 Thinking (via GitHub Copilot Pro)
Date: 2025-09-03
"""

import argparse
import logging
import os
import sys
import time
from typing import Dict, List, Optional, Set, Tuple

import pandas as pd
from pandas import DataFrame


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments for the Excel merger tool.

    Returns:
        argparse.Namespace: Parsed command-line arguments
    """
    parser = argparse.ArgumentParser(
        description="Merge multiple Excel worksheets into a single Excel file.",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument("input_files", nargs="+", help="One or more Excel (.xlsx) files to merge")

    parser.add_argument("-o", "--output", required=True, help="Path to the output Excel file")

    parser.add_argument(
        "-e",
        "--exclude",
        help="""Sheets to exclude from specific files.
Format: filename1:sheet1,sheet2;filename2:sheet3,sheet4
Example: data.xlsx:Sheet3,Hidden;report.xlsx:Summary""",
    )

    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose logging")

    return parser.parse_args()


def setup_logging(verbose: bool = False) -> logging.Logger:
    """
    Configure logging based on verbosity level.

    Args:
        verbose (bool): If True, set log level to DEBUG, otherwise INFO

    Returns:
        logging.Logger: Configured logger instance
    """
    log_level = logging.DEBUG if verbose else logging.INFO

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    return logging.getLogger("excel_merger")


def parse_exclusion_list(exclusion_str: str) -> Dict[str, List[str]]:
    """
    Parse the exclusion string into a dictionary mapping filenames to lists of sheets to exclude.

    Args:
        exclusion_str (str): String in format "filename1:sheet1,sheet2;filename2:sheet3,sheet4"

    Returns:
        Dict[str, List[str]]: Dictionary with filenames as keys and lists of sheets to exclude as values
    """
    if not exclusion_str:
        return {}

    exclusions: Dict[str, List[str]] = {}

    # Split by semicolon to get file-specific exclusions
    file_exclusions = exclusion_str.split(";")

    for file_exclusion in file_exclusions:
        if not file_exclusion:
            continue

        # Split by colon to separate filename and sheet list
        parts = file_exclusion.split(":", 1)
        if len(parts) != 2:
            continue

        filename, sheets_str = parts
        sheet_list = [sheet.strip() for sheet in sheets_str.split(",") if sheet.strip()]

        if sheet_list:
            exclusions[filename] = sheet_list

    return exclusions


def should_exclude_sheet(filename: str, sheet_name: str, exclusions: Dict[str, List[str]]) -> bool:
    """
    Determine if a sheet should be excluded based on exclusion rules.

    Args:
        filename (str): Name of the Excel file
        sheet_name (str): Name of the sheet
        exclusions (Dict[str, List[str]]): Dictionary of exclusion rules

    Returns:
        bool: True if sheet should be excluded, False otherwise
    """
    basename = os.path.basename(filename)
    return sheet_name in exclusions.get(basename, []) or sheet_name in exclusions.get(filename, [])


def verify_column_consistency(
    dataframes: Dict[Tuple[str, str], DataFrame],
) -> Tuple[bool, Set[str], Dict[Tuple[str, str], Set[str]]]:
    """
    Verify that all dataframes have the same columns (case-insensitive, ignoring leading/trailing spaces).

    Args:
        dataframes (Dict[Tuple[str, str], DataFrame]): Dictionary of dataframes keyed by (filename, sheet_name)

    Returns:
        Tuple[bool, Set[str], Dict[Tuple[str, str], Set[str]]]:
            - Whether columns are consistent
            - Set of canonical column names
            - Dictionary mapping (filename, sheet_name) to its unique columns (if any inconsistencies)
    """
    if not dataframes:
        return True, set(), {}

    # Get the first dataframe's columns as the reference
    first_key = next(iter(dataframes.keys()))
    reference_columns = {col.strip().lower(): col for col in dataframes[first_key].columns}

    inconsistencies = {}
    all_consistent = True

    for (filename, sheet_name), df in dataframes.items():
        sheet_columns_lower = {col.strip().lower() for col in df.columns}

        # Check if this sheet has the same columns (case-insensitive, ignoring spaces) as the reference
        if set(reference_columns.keys()) != sheet_columns_lower:
            all_consistent = False

            # Identify the unique columns in this sheet compared to the reference
            missing_columns = set(reference_columns.keys()) - sheet_columns_lower
            extra_columns = sheet_columns_lower - set(reference_columns.keys())

            if missing_columns or extra_columns:
                mismatched_cols = set()
                for col in missing_columns:
                    mismatched_cols.add(f"Missing: {reference_columns[col]}")
                for col in extra_columns:
                    # Get the original column name before normalization
                    original_extra_cols = [c for c in df.columns if c.strip().lower() == col]
                    for extra_col in original_extra_cols:
                        mismatched_cols.add(f"Extra: {extra_col}")
                inconsistencies[(filename, sheet_name)] = mismatched_cols

    # Return the canonical column names (from the first sheet)
    return all_consistent, set(reference_columns.values()), inconsistencies


def reorder_columns(df: DataFrame, column_order: List[str]) -> DataFrame:
    """
    Reorder dataframe columns to match the given order, ignoring case and whitespace.

    Args:
        df (DataFrame): The dataframe to reorder
        column_order (List[str]): The desired column order

    Returns:
        DataFrame: Dataframe with reordered columns
    """
    # Create a mapping from normalized columns (lowercase, stripped) to actual case of columns in the dataframe
    df_columns_map = {col.strip().lower(): col for col in df.columns}

    # Create the new column order using the actual case from the dataframe
    new_order = []
    for col in column_order:
        normalized_col = col.strip().lower()
        if normalized_col in df_columns_map:
            new_order.append(df_columns_map[normalized_col])

    # Return the dataframe with reordered columns
    return df[new_order]


def merge_excel_files(
    input_files: List[str],
    output_file: str,
    exclusions: Dict[str, List[str]],
    logger: logging.Logger,
) -> bool:
    """
    Merge multiple Excel files into a single output file.

    Args:
        input_files (List[str]): List of input Excel file paths
        output_file (str): Output Excel file path
        exclusions (Dict[str, List[str]]): Dictionary of sheets to exclude per file
        logger (logging.Logger): Logger instance

    Returns:
        bool: True if successful, False otherwise
    """
    start_time = time.time()

    # Dictionary to store dataframes with (filename, sheet_name) as key
    dataframes: Dict[Tuple[str, str], DataFrame] = {}

    # Reference to the first sheet's columns for ordering
    first_sheet_columns: Optional[List[str]] = None

    # Process each input file
    for input_file in input_files:
        if not os.path.exists(input_file):
            logger.error(f"Input file does not exist: {input_file}")
            return False

        try:
            # Get all sheet names
            excel_file = pd.ExcelFile(input_file)
            sheet_names = excel_file.sheet_names

            # Sort sheet names alphabetically for consistent processing
            sheet_names.sort()

            filename = os.path.basename(input_file)
            logger.info(f"Processing file: {filename}")

            processed_sheets = []
            total_rows_added = 0
            total_empty_rows_skipped = 0

            for sheet_name in sheet_names:
                if should_exclude_sheet(input_file, str(sheet_name), exclusions):
                    logger.info(f"  Excluding sheet: {sheet_name}")
                    continue

                # Read the sheet into a dataframe, ignoring formulas
                df = pd.read_excel(input_file, sheet_name=sheet_name, engine="openpyxl")

                # Skip completely empty sheets
                if df.empty:
                    logger.info(f"  Skipping empty sheet: {sheet_name}")
                    continue

                # Count and remove empty rows
                initial_rows = len(df)
                df = df.dropna(how="all")
                empty_rows_skipped = initial_rows - len(df)
                total_empty_rows_skipped += empty_rows_skipped

                # Store the first sheet's column order if this is the first sheet we're processing
                if first_sheet_columns is None:
                    first_sheet_columns = list(df.columns)

                # Add source information columns
                df["Source File"] = filename
                df["Source Sheet"] = sheet_name

                # Store the dataframe
                dataframes[(input_file, str(sheet_name))] = df
                processed_sheets.append(sheet_name)
                total_rows_added += len(df)

                logger.info(
                    f"  Processed sheet: {sheet_name} - {len(df)} rows added, {empty_rows_skipped} empty rows skipped"
                )

            logger.info(
                f"  Processed {len(processed_sheets)} sheets from {filename}: {', '.join(processed_sheets)}"
            )
            logger.info(
                f"  Total rows added: {total_rows_added}, Total empty rows skipped: {total_empty_rows_skipped}"
            )

        except Exception as e:
            logger.error(f"Error processing file {input_file}: {str(e)}")
            return False

    # Verify column consistency across all sheets
    is_consistent, _, inconsistencies = verify_column_consistency(dataframes)

    if not is_consistent:
        logger.error("Column inconsistency detected across sheets:")
        for (filename, sheet_name), mismatched_cols in inconsistencies.items():
            logger.error(
                f"  {os.path.basename(filename)}/{sheet_name} has inconsistent columns: {', '.join(mismatched_cols)}"
            )
        return False

    if not dataframes:
        logger.error("No data to merge. All sheets may be empty or excluded.")
        return False

    # Reorder columns in all dataframes to match the first sheet
    if first_sheet_columns:
        # Add source columns to the reference order
        reference_order = first_sheet_columns + ["Source File", "Source Sheet"]

        # Reorder all dataframes to match
        for key in dataframes:
            dataframes[key] = reorder_columns(dataframes[key], reference_order)

    # Merge all dataframes
    merged_df = pd.concat(dataframes.values(), ignore_index=True)

    # Remove any remaining completely empty rows
    initial_rows = len(merged_df)
    merged_df = merged_df.dropna(how="all")
    final_empty_rows_removed = initial_rows - len(merged_df)

    if final_empty_rows_removed > 0:
        logger.info(
            f"Removed {final_empty_rows_removed} completely empty rows from the final merged dataset"
        )

    # Write the merged dataframe to the output file
    try:
        # Create the directory for the output file if it doesn't exist
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # Write to Excel file
        merged_df.to_excel(output_file, index=False, engine="openpyxl")

        elapsed_time = time.time() - start_time
        logger.info(f"Successfully merged {len(dataframes)} sheets into {output_file}")
        logger.info(f"Total rows in output file: {len(merged_df)}")
        logger.info(f"Operation completed in {elapsed_time:.2f} seconds")

        return True

    except Exception as e:
        logger.error(f"Error writing to output file {output_file}: {str(e)}")
        return False


def main() -> int:
    """
    Main entry point for the Excel merger tool.

    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    args = parse_arguments()
    logger = setup_logging(args.verbose)

    logger.info("Excel Sheet Merger starting")
    logger.info(f"Input files: {', '.join(args.input_files)}")
    logger.info(f"Output file: {args.output}")

    # Parse exclusion list
    exclusions = parse_exclusion_list(args.exclude) if args.exclude else {}
    if exclusions:
        logger.info(f"Exclusion rules: {exclusions}")

    # Execute the merge operation
    success = merge_excel_files(
        input_files=args.input_files, output_file=args.output, exclusions=exclusions, logger=logger
    )

    if success:
        logger.info("Excel Sheet Merger completed successfully")
        return 0
    else:
        logger.error("Excel Sheet Merger failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
