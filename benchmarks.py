import asyncio
import os
import time
import json
import base64
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed


from mistral_calls import async_lechat_call, async_ocr


async def bench_lechat_completions(logger, batch_size, csv_records, model, client, output_file, register_answers, answer_file, tool):
        with open(answer_file, "w") as output_answer_file:
            output_answer_file.write("[\n")
            output_answer_file.flush()

            for i in range(0, len(csv_records), batch_size):
                batch = csv_records[i:i + batch_size]
                logger.info(f"Processing batch {i // batch_size + 1} with {len(batch)} records")

                # Start timer
                start_time = time.perf_counter()

                # Create tasks for the batch
                tasks = []
                for record in batch:
                    if tool == "completions":
                        logger.debug("Asking question: %s", record.question)
                        task = async_lechat_call(record.question, model, client)
                    elif tool == "summarize":
                        question = "SUMMARIZE THIS PARAGRAPH:" + record.SECTION_TEXT
                        logger.debug("Asking question: %s", question)
                        task = async_lechat_call(question, model, client)
                    elif tool == "translate":
                        question = "TRANSLATE THIS PARAGRAPH TO FRENCH:" + record.SECTION_TEXT
                        logger.debug("Asking question: %s", question)
                        task = async_lechat_call(question, model, client)
                    tasks.append(task)

                # Run tasks concurrently
                results = await asyncio.gather(*tasks, return_exceptions=True)

                # Process results
                for j, result in enumerate(results):
                    if isinstance(result, Exception):
                        logger.error(f"Error in batch {i // batch_size + 1}, record {j}: {result}")
                    else:
                        logger.info(f"Batch {i // batch_size + 1}, record {j}: Success")
                        logger.debug(f"Getting answer {result.choices[0].message.content}")
                        if register_answers:
                            if tool == "completions":
                                record_data = {
                                    "question": batch[j].question.replace('"', ''),
                                    "expected_answer": batch[j].answer.replace('"', ''),
                                    "answer": result.choices[0].message.content.replace('"', '')
                                }
                            elif tool == "summarize":
                                record_data = {
                                    "input": batch[j].SECTION_TEXT.replace('"', ''),
                                    "output": result.choices[0].message.content.replace('"', '')
                                }
                            elif tool == "translate":
                                record_data = {
                                    "input": batch[j].SECTION_TEXT.replace('"', ''),
                                    "output": result.choices[0].message.content.replace('"', '')
                                }

                            json.dump(record_data, output_answer_file)
                            output_answer_file.write(",\n")

                # Log time taken
                time_taken = time.perf_counter() - start_time
                logger.info(f"Finished batch {i // batch_size + 1} with {len(batch)} records in {time_taken:.2f} seconds")

                # Save output results
                output_file.write(f"{i // batch_size + 1},{len(batch)},{time_taken:.2f}\n")
                output_file.flush()
                output_answer_file.seek(output_answer_file.tell() - 2)  # Move back 2 bytes to overwrite the last comma
                output_answer_file.write("\n]")
                output_answer_file.flush()

                # Add a small delay between batches to avoid rate limiting
                await asyncio.sleep(1)


async def bench_ocr(logger, batch_size, model, files_list, client, output_file, register_answers, answer_file, tool):
        with open(answer_file, "w") as output_answer_file:
            output_answer_file.write("[\n")
            output_answer_file.flush()

            for i in range(0, len(files_list), batch_size):
                batch = files_list[i:i + batch_size]
                logger.info(f"Processing batch {i // batch_size + 1} with {len(batch)} records")

                # Start timer
                start_time = time.perf_counter()

                #### WARNING: object OCRResponse can't be used in 'await' expression ####
                #### hence using multithreading here instead of asyncio ####
                with ThreadPoolExecutor(max_workers=len(batch)) as executor:
                    # Submit tasks to the executor
                    futures = [executor.submit(process_pdf_file, record, model, client) for record in batch]

                results = []
                for future in as_completed(futures):
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        print(f"Error processing file: {e}")
                        results.append(None)


                for j, result in enumerate(results):
                    if isinstance(result, Exception):
                        logger.error(f"Error in batch {i // batch_size + 1}, record {j}: {result}")
                    else:
                        logger.info(f"Batch {i // batch_size + 1}, record {j}: Success")
                        answer = "\n\n".join([f"### Page {i+1}\n{result.pages[i].markdown}" for i in range(len(result.pages))])
                        logger.debug(f"Getting answer: ${answer}")
                        if register_answers:
                            record_data = {
                                "input": batch[j].replace('"', ''),
                                "output": answer
                            }
                            json.dump(record_data, output_answer_file)
                            output_answer_file.write(",\n")

                # Log time taken
                time_taken = time.perf_counter() - start_time
                logger.info(
                    f"Finished batch {i // batch_size + 1} with {len(batch)} records in {time_taken:.2f} seconds")
                # Save output results
                output_file.write(f"{i // batch_size + 1},{len(batch)},{time_taken:.2f}\n")
                output_file.flush()
                output_answer_file.seek(
                    output_answer_file.tell() - 2)  # Move back 2 bytes to overwrite the last comma
                output_answer_file.write("\n]")
                output_answer_file.flush()


def process_pdf_file(record, model, client):
    with open("resources/pdf/" + record, 'rb') as file:
        file_content = base64.b64encode(file.read()).decode('utf-8')
        return async_ocr(file_content, model, client)


