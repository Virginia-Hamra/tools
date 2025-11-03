# Create a GitHub Repo & Push Your Existing Code
1. Create the GitHub repository from terminal (using API)
```bash
# Replace "my-repo" with the name you want
curl -u your-github-username https://api.github.com/user/repos -d '{"name":"my-repo"}'
```

Or if you have a GitHub Personal Access Token:

```bash
curl -H "Authorization: token YOUR_GITHUB_TOKEN" https://api.github.com/user/repos -d '{"name":"my-repo"}'
```

2. In your existing project folder:
```bash
cd path/to/your/project

git init                     # If it's not already a git repo
git add .
git commit -m "Initial commit"
```

# Add the GitHub repo as remote
```bash
git remote add origin git@github.com:your-github-username/my-repo.git
```

# Push code to GitHub (main branch)
```bash
git branch -M main           # optional: renames master to main
git push -u origin main
```
or

From inside your project directory:

```bash
git init
git add .
git commit "adding files"
```

```bash
gh auth login
```
```bash
gh auth status
```
```bash
gh repo create my-repo --public --source=. --remote=origin --push
```