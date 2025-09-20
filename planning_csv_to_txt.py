# import pandas as pd

# chunk_size = 3000
# chunk_number = 1

# for chunk in pd.read_csv("planning_merged (3).csv", chunksize=chunk_size):
#     text_output = ""
#     for _, row in chunk.iterrows():
#         text_output += (
#             f"Objective: {row['objective']}\n"
#             f"Key Result: {row['keyresult']}\n"
#             f"Weekly Plan: {row['weekly plan']}\n"
#             f"Daily Plan: {row['daily plan']}\n\n"
#         )
    
#     # Optionally, save each chunk to a separate file
#     with open(f"./planning_raw/planning_text_chunk_{chunk_number}.txt", "w") as f:
#         f.write(text_output)
    
#     print(f"Processed chunk {chunk_number}")
#     chunk_number += 1


import os

# Folder containing your text files
folder_path = "planning_raw"
output_file = "merged_planning.txt"

# Get all text files in the folder
files = [f for f in os.listdir(folder_path) if f.endswith(".txt")]

# Sort files if you want them in order (optional)
files.sort()

# Merge all files
with open(output_file, "w") as outfile:
    for file_name in files:
        file_path = os.path.join(folder_path, file_name)
        with open(file_path, "r") as infile:
            outfile.write(infile.read() + "\n")  # add newline between files

print(f"All files merged into {output_file}")
