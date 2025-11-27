import argparse

def parse_args(logger):
    parser = argparse.ArgumentParser(description='Benchmark Mistral Tools',
                                     epilog="This program is intent to benchmark quickly the performance of Mistral Tools.")
    # Required arguments
    parser.add_argument('--api-key', required=True, type=str,
                        help="The API Key to use for the benchmark")
    parser.add_argument('--endpoint', required=False, type=str, default='https://api.mistral.ai',
                        help="The Endpoint to use for the benchmark")
    parser.add_argument('--tool', required=False, type=str, default='lechat',
                        help="The tool to benchmark")
    parser.add_argument('--model', required=False, type=str, default='mistral-medium-latest',
                        help="The model to use for the benchmark")
    parser.add_argument('--parallel-queries', required=False, type=int, default=10,
                        help="The number of queries in parallel")
    parser.add_argument('--queries', required=False, type=int, default=10,
                        help="The number of queries to make")
    parser.add_argument('--csv-file', required=False, type=str, default="",
                        help="CSV File of queries with structure: domain,topic,question_id,question,answer")
    parser.add_argument('--output-file', required=False, type=str,
                        default="/tmp/output.csv", help="CSV File of output results")
    parser.add_argument('--register-answers', required=False, type=bool,
                        default=True, help="To Register answers provided")
    parser.add_argument('--output-answer-file', required=False, type=str,
                        default="/tmp/output_answer.json", help="JSON File of output answers")

    args = parser.parse_args()

    logger.info("Benchmarking Mistral Tools with following parameters:")
    logger.debug("API Key: %s", args.api_key)
    logger.info("       *   Endpoint: %s", args.endpoint)
    logger.info("       *   CSV File: %s", args.csv_file)
    logger.info("       *   CSV File: %s", args.output_file)
    logger.info("       *   Tool: %s", args.tool)
    logger.info("       *   Model: %s", args.model)
    logger.info("       *   Parallel Queries: %s", args.parallel_queries)
    logger.info("       *   Queries: %s", args.queries)
    logger.info("       *   Register Answers: %s", args.register_answers)
    logger.info("       *   Answer File: %s", args.output_answer_file)

    return args
