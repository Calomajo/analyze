# Cursor Agent API Setup

## Important: Repository Requirement

The Cursor Agent API requires a **GitHub repository** to work. Agents are designed to analyze and modify code in repositories, not for general data analysis.

## Setup Options

### Option 1: Use an Existing Repository
Set the `CURSOR_REPOSITORY_URL` environment variable:
```bash
export CURSOR_REPOSITORY_URL=https://github.com/yourusername/your-repo
```

### Option 2: Create a Data Repository
1. Create a new GitHub repository
2. Add trader data files to it
3. Use that repository URL

### Option 3: Use Default Repository
Configure a default repository in Cursor settings at https://cursor.com/settings

## How It Works

The Cursor Agent API creates agents that:
1. Work on files in your repository
2. Can read and analyze data files
3. Can write analysis results to files
4. Are designed for code analysis, not direct chat

## Alternative Approach

Since Cursor Agent API is designed for repository-based work, you might want to:
1. Create a repository with trader data files
2. Have agents analyze those files
3. Read the results from the repository

Or consider using a different API that supports direct analysis without repositories.

