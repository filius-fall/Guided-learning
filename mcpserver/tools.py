import git
import subprocess


def get_git_changes():
    """
    Returns the git diff of the last commit.
    """
    repo = git.Repo(search_parent_directories=True)
    return repo.git.diff("HEAD~1..HEAD")


def precommit(commit_message: str):
    """
    Performs pre-commit actions: black formatting, stages changes, and commits.
    """
    print("Running black formatting...")
    try:
        subprocess.run(["black", "."], check=True)
        print("Black formatting complete.")
    except subprocess.CalledProcessError as e:
        print(f"Black formatting failed: {e}")
        return

    print("Staging changes...")
    repo = git.Repo(search_parent_directories=True)
    repo.git.add(all=True)
    print("Changes staged.")

    print(f"Committing with message: {commit_message}")
    repo.index.commit(commit_message)
    print("Commit complete.")


def push_to_remotes():
    """
    Pushes committed changes to the origin remote.
    """
    print("Pushing to origin remote...")
    repo = git.Repo(search_parent_directories=True)
    origin = repo.remote(name="origin")
    origin.push()
    print("Push complete.")
