
import csv
import sys
import random
from collections import namedtuple

# Define a namedtuple to represent the CSV data structure
CsvRecordQuestions = namedtuple('CsvRecord', ['domain', 'topic', 'question_id', 'question', 'answer'])

# ARTICLE_ID,TITLE,SECTION_TITLE,SECTION_TEXT
CsvRecordArticle = namedtuple('CsvRecord', ['ARTICLE_ID', 'TITLE', 'SECTION_TITLE', 'SECTION_TEXT'])


def parse_csv(logger, csv_file, sample_size, tool):
    """
    parse a csv file and render it as a list of object with attributes: domain,topic,question_id,question,answer 
    
    :param logger: Logger object for logging
    :param csv_file: Path to the CSV file to parse
    :param sample_size: Optional number of random records to return. If None, returns all records.
    :return: List of CsvRecord namedtuples containing the parsed data
    """
    try:
        logger.info(f"Starting to parse CSV file: {csv_file}")
        csv.field_size_limit(sys.maxsize)
        
        records = []
        with open(csv_file, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Check if the CSV has the expected columns
            if tool == "completions":
                expected_columns = {'domain', 'topic', 'question_id', 'question', 'answer'}
            elif tool == "summarize" or tool == "translate":
                expected_columns = {'ARTICLE_ID', 'TITLE', 'SECTION_TITLE', 'SECTION_TEXT'}
            else:
                raise ValueError(f"Unknown tool: {tool}")

            actual_columns = set(reader.fieldnames)
            
            if not expected_columns.issubset(actual_columns):
                missing_columns = expected_columns - actual_columns
                logger.error(f"CSV file is missing required columns: {missing_columns}")
                raise ValueError(f"CSV file is missing required columns: {missing_columns}")
            
            for row in reader:
                try:
                    if tool == "completions":
                        record = CsvRecordQuestions(
                            domain=row['domain'],
                            topic=row['topic'],
                            question_id=row['question_id'],
                            question=row['question'],
                            answer=row['answer']
                        )
                    elif tool == "summarize" or tool == "translate":
                        record = CsvRecordArticle(
                            ARTICLE_ID=row['ARTICLE_ID'],
                            TITLE=row['TITLE'],
                            SECTION_TITLE=row['SECTION_TITLE'],
                            SECTION_TEXT=row['SECTION_TEXT']
                        )

                    records.append(record)
                except Exception as e:
                    logger.warning(f"Skipping malformed row: {row}. Error: {e}")
                    continue
        
        logger.info(f"Successfully parsed {len(records)} records from CSV file")
        
        # If sample_size is specified, return random sample
        if sample_size is not None and sample_size > 0:
            if sample_size >= len(records):
                logger.info(f"Sample size {sample_size} is larger than available records ({len(records)}), returning all records")
                return records
            else:
                sampled_records = random.sample(records, sample_size)
                logger.info(f"Returning {sample_size} randomly sampled records")
                return sampled_records
        
        return records
        
    except FileNotFoundError:
        logger.error(f"CSV file not found: {csv_file}")
        raise
    except Exception as e:
        logger.error(f"Error parsing CSV file: {e}")
        raise