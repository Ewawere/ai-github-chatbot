"""
GitHub tools for the AI chatbot.
Clean, typed, and ready for tool-calling agents.
"""

from __future__ import annotations

import os
from typing import Any

from github import Github, GithubException, InputGitTreeElement
from github.Repository import Repository


def _get_github() -> Github:
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("GITHUB_TOKEN environment variable is not set")
    return Github(token)


def create_repository(
    name: str,
    description: str = "",
    private: bool = True,
    auto_init: bool = True,
) -> dict[str, Any]:
    """Create a new GitHub repository under the authenticated user."""
    g = _get_github()
    user = g.get_user()
    try:
        repo = user.create_repo(
            name=name,
            description=description,
            private=private,
            auto_init=auto_init,
        )
        return {
            "success": True,
            "name": repo.full_name,
            "url": repo.html_url,
            "clone_url": repo.clone_url,
            "private": repo.private,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def create_or_update_file(
    owner: str,
    repo_name: str,
    path: str,
    content: str,
    message: str,
    branch: str = "main",
) -> dict[str, Any]:
    """Create a new file or update an existing one."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        try:
            # Try to get existing file to obtain SHA
            existing = repo.get_contents(path, ref=branch)
            result = repo.update_file(
                path=path,
                message=message,
                content=content,
                sha=existing.sha,
                branch=branch,
            )
            action = "updated"
        except GithubException:
            # File does not exist → create it
            result = repo.create_file(
                path=path,
                message=message,
                content=content,
                branch=branch,
            )
            action = "created"

        return {
            "success": True,
            "action": action,
            "path": path,
            "commit_sha": result["commit"].sha,
            "url": result["content"].html_url,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def delete_file(
    owner: str,
    repo_name: str,
    path: str,
    message: str,
    branch: str = "main",
) -> dict[str, Any]:
    """Delete a file from the repository."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        contents = repo.get_contents(path, ref=branch)
        result = repo.delete_file(
            path=path,
            message=message,
            sha=contents.sha,
            branch=branch,
        )
        return {
            "success": True,
            "path": path,
            "commit_sha": result["commit"].sha,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def create_branch(
    owner: str,
    repo_name: str,
    branch_name: str,
    from_branch: str = "main",
) -> dict[str, Any]:
    """Create a new branch from an existing one."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        source = repo.get_branch(from_branch)
        repo.create_git_ref(
            ref=f"refs/heads/{branch_name}",
            sha=source.commit.sha,
        )
        return {
            "success": True,
            "branch": branch_name,
            "from": from_branch,
            "sha": source.commit.sha,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def create_pull_request(
    owner: str,
    repo_name: str,
    title: str,
    head: str,
    base: str = "main",
    body: str = "",
    draft: bool = False,
) -> dict[str, Any]:
    """Open a pull request."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        pr = repo.create_pull(
            title=title,
            body=body,
            head=head,
            base=base,
            draft=draft,
        )
        return {
            "success": True,
            "number": pr.number,
            "url": pr.html_url,
            "title": pr.title,
            "state": pr.state,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def create_issue(
    owner: str,
    repo_name: str,
    title: str,
    body: str = "",
    labels: list[str] | None = None,
) -> dict[str, Any]:
    """Create a new issue."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        issue = repo.create_issue(
            title=title,
            body=body,
            labels=labels or [],
        )
        return {
            "success": True,
            "number": issue.number,
            "url": issue.html_url,
            "title": issue.title,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def list_repository_contents(
    owner: str,
    repo_name: str,
    path: str = "",
    ref: str = "main",
) -> dict[str, Any]:
    """List files and directories at a given path."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        contents = repo.get_contents(path, ref=ref)
        if not isinstance(contents, list):
            contents = [contents]

        items = []
        for item in contents:
            items.append({
                "name": item.name,
                "path": item.path,
                "type": item.type,
                "size": item.size,
                "url": item.html_url,
            })
        return {"success": True, "items": items}
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def get_file_content(
    owner: str,
    repo_name: str,
    path: str,
    ref: str = "main",
) -> dict[str, Any]:
    """Read the content of a file."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        content = repo.get_contents(path, ref=ref)
        if isinstance(content, list):
            return {"success": False, "error": "Path is a directory, not a file"}
        return {
            "success": True,
            "path": path,
            "content": content.decoded_content.decode("utf-8"),
            "sha": content.sha,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def list_branches(owner: str, repo_name: str) -> dict[str, Any]:
    """List all branches in a repository."""
    g = _get_github()
    try:
        repo = g.get_repo(f"{owner}/{repo_name}")
        branches = [b.name for b in repo.get_branches()]
        return {"success": True, "branches": branches}
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


def get_authenticated_user() -> dict[str, Any]:
    """Return information about the currently authenticated GitHub user."""
    g = _get_github()
    try:
        user = g.get_user()
        return {
            "success": True,
            "login": user.login,
            "name": user.name,
            "url": user.html_url,
            "public_repos": user.public_repos,
        }
    except GithubException as e:
        return {"success": False, "error": str(e.data.get("message", e))}


# Tool definitions for the LLM (OpenAI-compatible format)
GITHUB_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_repository",
            "description": "Create a new GitHub repository under the authenticated user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Repository name"},
                    "description": {"type": "string", "description": "Short description"},
                    "private": {"type": "boolean", "description": "Whether the repo should be private", "default": True},
                    "auto_init": {"type": "boolean", "description": "Initialize with a README", "default": True},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_or_update_file",
            "description": "Create a new file or update an existing file in a repository.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                    "path": {"type": "string", "description": "File path relative to repo root"},
                    "content": {"type": "string", "description": "Full file content"},
                    "message": {"type": "string", "description": "Commit message"},
                    "branch": {"type": "string", "default": "main"},
                },
                "required": ["owner", "repo_name", "path", "content", "message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "Delete a file from a repository.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                    "path": {"type": "string"},
                    "message": {"type": "string"},
                    "branch": {"type": "string", "default": "main"},
                },
                "required": ["owner", "repo_name", "path", "message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_branch",
            "description": "Create a new branch from an existing branch.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                    "branch_name": {"type": "string"},
                    "from_branch": {"type": "string", "default": "main"},
                },
                "required": ["owner", "repo_name", "branch_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_pull_request",
            "description": "Open a pull request.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                    "title": {"type": "string"},
                    "head": {"type": "string", "description": "Branch containing the changes"},
                    "base": {"type": "string", "default": "main"},
                    "body": {"type": "string"},
                    "draft": {"type": "boolean", "default": False},
                },
                "required": ["owner", "repo_name", "title", "head"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_issue",
            "description": "Create a new GitHub issue.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                    "labels": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["owner", "repo_name", "title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_repository_contents",
            "description": "List files and folders in a repository path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                    "path": {"type": "string", "default": ""},
                    "ref": {"type": "string", "default": "main"},
                },
                "required": ["owner", "repo_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_file_content",
            "description": "Read the full content of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                    "path": {"type": "string"},
                    "ref": {"type": "string", "default": "main"},
                },
                "required": ["owner", "repo_name", "path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_branches",
            "description": "List all branches in a repository.",
            "parameters": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo_name": {"type": "string"},
                },
                "required": ["owner", "repo_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_authenticated_user",
            "description": "Get information about the currently authenticated GitHub user.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def execute_github_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Dispatch a tool call to the correct function."""
    mapping = {
        "create_repository": create_repository,
        "create_or_update_file": create_or_update_file,
        "delete_file": delete_file,
        "create_branch": create_branch,
        "create_pull_request": create_pull_request,
        "create_issue": create_issue,
        "list_repository_contents": list_repository_contents,
        "get_file_content": get_file_content,
        "list_branches": list_branches,
        "get_authenticated_user": get_authenticated_user,
    }
    func = mapping.get(name)
    if not func:
        return {"success": False, "error": f"Unknown tool: {name}"}
    try:
        return func(**arguments)
    except Exception as e:
        return {"success": False, "error": str(e)}
