import argparse
import time
from binscan.main import create_database
from binscan.project_handler.project import get_pacman_project_list, get_projects_list

from concurrent.futures import as_completed
import concurrent.futures
from itertools import islice

def _chunks(iterable, n):
    """Yield successive lists of length *n* from *iterable*."""
    it = iter(iterable)
    while (chunk := list(islice(it, n))):
        yield chunk

def arguemnts_generator():
    parser = argparse.ArgumentParser(
        description="CLI for managing the binary symbols database."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    # Create subcommand
    create_parser = subparsers.add_parser(
        "create", help="Create the binary symbols database (resource-intensive)."
    )
    # View subcommand
    view_parser = subparsers.add_parser(
        "view", help="View the database files by project or binary."
    )
    view_parser.add_argument(
        "-p", "--project", type=str, help="Specify the project to view."
    )
    view_parser.add_argument(
        "-b", "--binary", type=str, help="Specify the binary to view."
    )
    # Update subcommand
    update_parser = subparsers.add_parser(
        "update", help="Update a specified project in the database."
    )
    update_parser.add_argument(
        "project", type=str, help="The project to update in the database."
    )
    refresh_package = subparsers.add_parser(
        "refresh", help="Refresh the package cache from arch"
    )
    args = parser.parse_args()
    return args

def view_database(project=None, binary=None):
    if project:
        print(f"Viewing database entries for project: {project}")
    elif binary:
        print(f"Viewing database entries for binary: {binary}")
    else:
        print("Viewing all database entries.")

def update_project(project):
    print(f"Updating project: {project} in the database...")
    time.sleep(2)
    print("Update completed.")

def refresh_project_cache():
    print(f"Refreshing project cache")
    time.sleep(2)
    print(f"Done!")

def main():
    args = arguemnts_generator()
    if args.command == "create":
        print("Starting Database Creation")
        # pl = get_projects_list()
        pl = get_pacman_project_list()
        batches = list(_chunks(pl, 20))   
        # create_database(pl, step=5)
        with concurrent.futures.ProcessPoolExecutor(max_workers=6) as executor:
            futures = [executor.submit(create_database, batch, 5, True)
                        for batch in batches]
            for f in as_completed(futures):
                try:
                    f.result()
                except Exception as e:
                    print(f"Process pool: {e}")
        
        print("Database Creation Complete! Congratulations")

    elif args.command == "view":
        view_database(project=args.project, binary=args.binary)
    elif args.command == "update":
        update_project(args.project)
    elif args.command == "refresh":
        refresh_project_cache()

# print(f"what is the name: {__name__}")
if __name__ == "__main__":
    main()
