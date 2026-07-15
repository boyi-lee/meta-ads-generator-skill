# Rollback

```bash
git switch main
git branch -D feature/product-verified-creative-loop
```

If a Codex symbolic link was installed, remove only the link:

```bash
unlink ~/.codex/skills/meta-ads-generator
```

Do not delete the Repository unless it is no longer required.
