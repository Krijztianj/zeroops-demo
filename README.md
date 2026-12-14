# Genie ZeroOps demo bundle

Two jobs that run from Git:

- `zeroops_demo_bronze_orders` (upstream): writes `orders`
- `zeroops_demo_gold_daily_revenue` (downstream): reads `orders.price`, writes `daily_revenue`

The break: a "refactor" commit renames `price` to `amount` in bronze. Bronze stays green, because `overwriteSchema` hides the change. Gold goes red. The failure is in gold, but the root cause is a commit in bronze.

## Try it yourself

You need a Databricks workspace with Unity Catalog and serverless compute, a catalog you can create schemas in, the [Databricks CLI](https://docs.databricks.com/dev-tools/cli/install.html) and a GitHub account.

1. **Fork this repo** and clone your fork. The jobs pull their code from GitHub, so you need a copy you can push to.
2. In `databricks.yml`, under `targets.dev.variables`, set `git_url` to your fork and `catalog` to your own catalog.
3. **Start from the working version.** This repo may be in its broken state. If `src/bronze_orders.py` says `alias("amount")`, change it back to `alias("price")`:

   ```bash
   sed -i.bak 's/alias("amount")/alias("price")/' src/bronze_orders.py && rm src/bronze_orders.py.bak
   ```

4. Commit and push to `main` in your fork:

   ```bash
   git commit -am "Set up my own copy" && git push
   ```

5. Log in with `databricks auth login --host https://<your-workspace-url>`.
6. Do steps 1 and 2 of the [one-time setup](#one-time-setup): turn on the preview and add a Git credential.
7. Run all the commands in [Before recording](#before-recording-within-24-h-of-filming), so that gold ends up failing. You don't have to record anything.
8. **Configure ZeroOps** within 24 hours of the failed run, because it only looks back that far:
   1. In the sidebar, go to **Jobs & Pipelines** → **Open ZeroOps**.
   2. Click **Configure**.
   3. In the Genie Code chat, enter `only my owned jobs, no schemas`. This makes ZeroOps monitor every job you own, not only the two in this demo.
   4. Check that the configuration card shows 0 schemas.

   > **Cost warning:** ZeroOps can also monitor schemas. Adding a schema turns on Data Quality Monitoring (Anomaly Detection) for it, which costs extra DBUs. In one setup, it was turned on for all 19 schemas the user owned. This demo only needs jobs. If schemas were added, ask Genie Code to remove them and to turn off Data Quality Monitoring on them.

9. Open the insight for the gold job and follow [On camera](#on-camera) from step 3 to review the root cause, create the PR and get gold green again.

When ZeroOps proposes a fix, open the pull request against **your fork**. GitHub may suggest this repo as the base by default.

## One-time setup

1. **Turn on the preview** (workspace admin): avatar (top right) → **Previews** → find **Genie ZeroOps** → toggle **On**.
2. **Add a Git credential**: avatar → **Settings** → **User** → **Linked accounts** → **Git integration** → provider **GitHub** → sign in or paste a PAT. The PAT needs read access to the repo, plus write access if ZeroOps should push the fix branch.
3. **Push this folder as the root of a GitHub repo**, e.g. `zeroops-demo`.
4. Set `git_url` in `databricks.yml` (`targets.dev.variables`). Change `catalog` too, to one where you can create schemas.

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
2. **Configure** → in the Genie Code chat: `only my owned jobs, no schemas` (schemas add Data Quality Monitoring costs)
3. Open the insight → walk through what failed, the root cause and the proposed fix
4. **Create PR** → push to a **new branch** (not `main`, which would commit directly and skip review) → open the PR from the link → merge
5. `databricks bundle run gold_daily_revenue` → green. The insight auto-resolves after the next successful run, usually within ~15 min.

## Reset for another take

```bash
# Restores price by reverting the latest refactor commit. If you merged a fix, revert that commit first.
git revert --no-edit "$(git log -1 --format=%H --grep='^refactor: align order columns')" && git push
databricks bundle run bronze_orders
databricks bundle run gold_daily_revenue
```

## Teardown

```bash
databricks bundle destroy -t dev
```
