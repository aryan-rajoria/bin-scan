#!/bin/zsh

# kill all the processes created
ps -aux | grep ./binscan/cli.py | awk '{print $2}' | xargs -r kill 
# stop all docker containers
docker ps -a | awk '{print $1}' | xargs -r docker stop
# rm all docker conatiners
docker ps -a | awk '{print $1}' | xargs -r docker rm
# remove database and nohup file

folder_name="databases"

if [ -d "$folder_name" ]; then
  # Check if there is at least one file inside the folder
  if ls -A "$folder_name" | grep -vqE '^\.{1,2}$'; then
    echo "There are files in '$folder_path' folder. Remove the files to continue"
    exit 1
  else
    rm -r "$folder_name"
    mkdir "$folder_name"
    echo "Recreated $folder_name"
  fi
else
  echo "No folder"
  mkdir "$folder_name"
fi

rm nohup.out

nohup /home/great/miniconda3/envs/binscan/bin/python ./binscan/cli.py create