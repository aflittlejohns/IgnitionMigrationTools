"""
This module's purpose is to provide function which will build alarm tag json files for Importing
into the ignition designer.
"""
import json

import regex as re



def generate_e_designer_alarms(inputTextFile, outputJsonFile):
    # regex so far (^DB\d{1,}.DBX\d{1,}.)\sAlarm\s(\d{2,3}):\S{1,}

    tags = []
    name = ""
    comment = ""
    defaultValue = ""
    await_name_end = False
    await_io_end = False
    await_comment_end = False
    names_collection_for_page_done = False
    NAME_COL_MAX_LEN = 21
    IO_COL_MAX_LEN = 11
    COMMENT_COL_MAX_LEN = 13

    names = []
    ios = []
    comments = []

    with open(inputTextFile, encoding="utf-8") as file:
        content = file.read().splitlines()

        for line in content:
            if line.startswith('Page'):
                ## remove Page indexing from line
                print(line)
                pattern = r'([\D|_]{1,}\d)'
                bits = re.findall(pattern, line)
                if len(bits) > 2:
                    names.append(bits[2])
                    if len(bits[2]) >= NAME_COL_MAX_LEN:
                        await_name_end = True


            if len(line) <= NAME_COL_MAX_LEN and not names_collection_for_page_done:
                if not (line.startswith('I/O')
                        or line.startswith('Comment')
                        or await_name_end
                        or line.startswith('DB')):
                            if await_name_end:
                                names[-1] += line
                                await_name_end = False
                            else:
                                names.append(line)

                else:
                    names_collection_for_page_done = True
                    continue
            if names_collection_for_page_done:
                if line.startswith('DB'):
                    tokens = line.split(None, 1)
                    if len(tokens) > 0:
                        ios.append(tokens[0])
                        token_zero_len = len(tokens[0])
                        if len(tokens[0]) == IO_COL_MAX_LEN:
                            await_io_end = True
                    if len(tokens) > 1:
                        token_one_len = len(tokens[1])
                        comments.append(tokens[1])
                        if len(tokens[1]) >= COMMENT_COL_MAX_LEN:
                            await_comment_end = True
                    else:
                        comments.append("") # add empty comment to align array index with other arrays


                elif await_io_end:
                    ios[-1] += line
                    await_io_end = False
                    continue
                elif await_comment_end and not await_io_end:
                    comments[-1] += ' ' + line
                    await_comment_end = False
                    continue

            if line.startswith('Project'):
                names_collection_for_page_done = False
                continue
    tag_provider = "[default]"
    for name, item_path, comment in zip(names, ios, comments):
        opc_item_path = f"ns\u003d1;s\u003d{tag_provider}{item_path}"
        alarm_tag_json = {
            "valueSource": "opc",
            "opcItemPath": opc_item_path,
            "dataType": "Boolean",
            "alarms": [
                {
                    "mode": "Inequality",
                    "name": "Alarm",
                    "label": "Default",
                    "displayPath": comment,
                    "ackMode": "Auto"
                }
            ],
            "name": name,
            "tagType": "AtomicTag",
            "opcServer": "Ignition OPC UA Server"
            }
        tags.append(alarm_tag_json)


    with open(outputJsonFile, 'w') as f:
        json.dump(tags, f, indent=4)

if __name__ == "__main__":
    generate_e_designer_alarms('./in/alarms.txt', './out/alarms.json')
