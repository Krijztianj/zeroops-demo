# Genie ZeroOps demo bundle

Two jobs that run from Git:

- `zeroops_demo_bronze_orders` (upstream): writes `orders`
- `zeroops_demo_gold_daily_revenue` (downstream): reads `orders.price`, writes `daily_revenue`

The break: a "refactor" commit renames `price` to `amount` in bronze. Bronze stays green, because `overwriteSchema` hides the change. Gold goes red. The failure is in gold, but the root cause is a commit in bronze.

## One-time setup

1. **Turn on the preview** (workspace admin): avatar (top right) → **Previews** → find **Genie ZeroOps** → toggle **On**.
2. **Add a Git credential**: avatar → **Settings** → **User** → **Linked accounts** → **Git integration** → provider **GitHub** → sign in or paste a PAT. The PAT needs read access to the repo, plus write access if ZeroOps should push the fix branch.
3. **Push this folder as the root of a GitHub repo**, e.g. `zeroops-demo`.
4. Set `git_url` in `databricks.yml` (`targets.dev.variables`). Change `catalog` too if you don't have `main`.

## Before recording (within 24 h of filming)

ZeroOps only backfills the **previous 24 hours** when you configure it, so run the failure less than 24 hours before you configure it on camera.

```bash
# 1. Deploy
databricks bundle deploy -t dev

# 2. Happy path: both green, so there's a working baseline in run history
databricks bundle run bronze_orders
databricks bundle run gold_daily_revenue

# 3. The breaking "refactor" commit
sed -i.bak 's/alias("price")/alias("amount")/' src/bronze_orders.py && rm src/bronze_orders.py.bak
git commit -am "refactor: align order columns with source system naming"
git push

# 4. Break it (jobs pull from Git at run time, no redeploy needed)
databricks bundle run bronze_orders        # green
databricks bundle run gold_daily_revenue   # red: price cannot be resolved
```

## On camera

1. Sidebar → **Jobs & Pipelines** → **Open ZeroOps**
2. **Configure** → in the Genie Code chat: `all owned jobs`
3. Open the insight → walk through what failed, the root cause and the proposed fix
4. **Create PR** → push to a **new branch** (not `main`, which would commit directly and skip review) → open the PR from the link → merge
5. `databricks bundle run gold_daily_revenue` → green. The insight auto-resolves after the next successful run, usually within ~15 min.

## Reset for another take

```bash
git revert --no-edit HEAD && git push   # restores price (also undoes a merged fix if you revert that commit)
databricks bundle run bronze_orders
databricks bundle run gold_daily_revenue
```

## Teardown

```bash
databricks bundle destroy -t dev
```
