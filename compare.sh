#!/bin/bash

# Define the two folders to compare
FOLDER1="./bin_scan"
FOLDER2="./trials/test2/bin_scan"

# Define the file extension to compare (e.g., .txt, .csv, .py)
EXTENSION=".txt"

# Check if the folders exist
if [ ! -d "$FOLDER1" ]; then
  echo "Error: Folder1 '$FOLDER1' does not exist."
  exit 1
fi

if [ ! -d "$FOLDER2" ]; then
  echo "Error: Folder2 '$FOLDER2' does not exist."
  exit 1
fi

# Find all files with the specified extension in both folders
FILES1=$(find "$FOLDER1" -type f -name "*$EXTENSION" -printf "%f\n" | sort)
FILES2=$(find "$FOLDER2" -type f -name "*$EXTENSION" -printf "%f\n" | sort)

# Create arrays to store the file names
readarray -t ARRAY1 <<< "$FILES1"
readarray -t ARRAY2 <<< "$FILES2"

# Compare the files using diff
for file1 in "${ARRAY1[@]}"; do
  file2="$file1" # Assuming the file names are identical

  # Check if the file exists in the second folder
  if [[ " ${ARRAY2[*]} " == *" $file2 "* ]]; then
    # File exists in both folders, compare contents using diff
    diff "$FOLDER1/$file1" "$FOLDER2/$file2"
    if [ $? -ne 0 ]; then # Check if diff found differences.
      echo "Files '$file1' are different."
    else
      echo "Files '$file1' are identical."
    fi
  else
    echo "File '$file1' exists only in '$FOLDER1'."
  fi
done

# Check for files that exist only in the second folder
for file2 in "${ARRAY2[@]}"; do
  if [[ ! " ${ARRAY1[*]} " == *" $file2 "* ]]; then
    echo "File '$file2' exists only in '$FOLDER2'."
  fi
done

exit 0