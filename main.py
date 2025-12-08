#
# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#  http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
#

import logging
from args_parser import parse_args
from parse_csv import parse_csv
from mistral_calls import initiate_client
from benchmarks import *
import os
import random


def main(logger):
    # Parse arguments
    args = parse_args(logger)

    # Parse CSV file to get records examples
    if args.tool == "completions":
        if args.csv_file == "":
            csv_file="resources/AA-Omniscience_dataset_public.csv"
        else:
            csv_file=args.csv_file
        csv_records = parse_csv(logger, csv_file, args.queries, args.tool)
    elif args.tool == "summarize" or args.tool == "translate":
        if args.csv_file == "":
            csv_file="resources/enwiki.csv"
        else:
            csv_file=args.csv_file
        csv_records = parse_csv(logger, csv_file, args.queries, args.tool)
    elif args.tool == "ocr":
        r = random.randint(0, args.queries)
        files_list = os.listdir("resources/pdf/")[r:r+args.queries]
        logger.info("Using OCR")
    else:
        logger.error("Tool not supported")
        exit(1)

    # Initialize client
    client = initiate_client(args.api_key, args.endpoint)

    # Initialize Output report
    with open(args.output_file, 'w') as output_file:
        output_file.write("Batch_Number,Records_Processed,Time_Taken_Seconds\n")
        output_file.flush()

        # Run benchmark
        if args.tool == "completions" or args.tool == "summarize" or args.tool == "translate":
            asyncio.run(bench_lechat_completions(logger, args.parallel_queries, csv_records, args.model,
                                                 client, output_file, args.register_answers, args.output_answer_file, args.tool))
        elif args.tool == "ocr":
            asyncio.run(bench_ocr(logger, args.parallel_queries, args.model, files_list,
                                         client, output_file, args.register_answers, args.output_answer_file, args.tool))

        # TODO: Add other benchmarks here

if __name__ == "__main__":
    # Prepare logger
    logger = logging.getLogger("mistral_bench")
    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(console_handler)

    main(logger)
