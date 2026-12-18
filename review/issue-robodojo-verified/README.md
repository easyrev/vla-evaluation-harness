# Issue robodojo-verified: verified-sync — execution record

Handoff: [handoff.md](handoff.md) (verbatim). This record states facts only; reviewers judge them.

## Branches and commits

| Role | Ref | Commit |
| --- | --- | --- |
| Pure PR | none — review-only stage (`<pure-ref>`) | `50ae01c2255aba17b60672fc2b752e747b516ee6` |
| Review | `review/robodojo-verified-sync` (local only, fork `easyrev/vla-evaluation-harness`) | `HEAD` (single review-material commit atop `50ae01c2255aba17b60672fc2b752e747b516ee6`) |
| Upstream baseline (`allenai/vla-evaluation-harness`) | `main` | [`50ae01c2255aba17b60672fc2b752e747b516ee6`](https://github.com/allenai/vla-evaluation-harness/tree/50ae01c2255aba17b60672fc2b752e747b516ee6) |
| RoboDojo pinned base (PR 226) | `RoboDojo-Benchmark/RoboDojo` | [`c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921`](https://github.com/RoboDojo-Benchmark/RoboDojo/tree/c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921) |
| RoboDojo target (`main` / PR 96 + PR 104, 108, 113, 115) | `RoboDojo-Benchmark/RoboDojo` | [`d419d611ff7c5541be986c43e63420fa70e792c8`](https://github.com/RoboDojo-Benchmark/RoboDojo/tree/d419d611ff7c5541be986c43e63420fa70e792c8) |
| XPolicyLab submodule at `c3af1ac` | `XPolicyLab/XPolicyLab` | [`5d0be1499634d3176258c8f2e31f5fe816497b0a`](https://github.com/XPolicyLab/XPolicyLab/tree/5d0be1499634d3176258c8f2e31f5fe816497b0a) |
| XPolicyLab submodule at `d419d61` | `XPolicyLab/XPolicyLab` | [`e17e8b0934d193374a1aa16d90c9f0c64ca46d2e`](https://github.com/XPolicyLab/XPolicyLab/tree/e17e8b0934d193374a1aa16d90c9f0c64ca46d2e) |
| XPolicyLab `openpi` pin in `robodojo_pi05.py` | `XPolicyLab/XPolicyLab` | [`fe71eb54675cef495fea817a637386a4f4529153`](https://github.com/XPolicyLab/XPolicyLab/tree/fe71eb54675cef495fea817a637386a4f4529153) |
| Upstream PR | not opened | — |

Sibling approaches: none.

## Scope & pin checks

- **Harness pin locations for `c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921`**:
  - [`docker/Dockerfile.robodojo#L8`](https://github.com/allenai/vla-evaluation-harness/blob/50ae01c2255aba17b60672fc2b752e747b516ee6/docker/Dockerfile.robodojo#L8) (comment documenting how `ARG BASE_IMAGE=robodojo:cuda12.8` is built)
  - [`configs/benchmarks/robodojo/README.md#L26`](https://github.com/allenai/vla-evaluation-harness/blob/50ae01c2255aba17b60672fc2b752e747b516ee6/configs/benchmarks/robodojo/README.md#L26)
  - [`docs/reproductions/robodojo.md#L12`](https://github.com/allenai/vla-evaluation-harness/blob/50ae01c2255aba17b60672fc2b752e747b516ee6/docs/reproductions/robodojo.md#L12), [`L29`](https://github.com/allenai/vla-evaluation-harness/blob/50ae01c2255aba17b60672fc2b752e747b516ee6/docs/reproductions/robodojo.md#L29)
- **Harness commits after `50ae01c` touching `src/vla_eval/benchmarks/robodojo/` or `docker/Dockerfile.robodojo`**: `0` commits (`allenai/vla-evaluation-harness` `main` tip at both start and end checks is `50ae01c2255aba17b60672fc2b752e747b516ee6`).
- **RoboDojo commits after `d419d61` touching `src/eval_client/`, `env/seed_manager/`, `env/reward_manager/`, `src/vlm_rubric/`**: `0` commits (`RoboDojo-Benchmark/RoboDojo` `main` tip at both start and end checks is `d419d611ff7c5541be986c43e63420fa70e792c8`).

## Deliverables

1. **规则对照表（含 docstring 行号核验）**：[1-rule-comparison.md](1-rule-comparison.md)
2. **Adapter 未复刻但自动改变计分/成功判定的上游改动**：[2-unreplicated-scoring-changes.md](2-unreplicated-scoring-changes.md)
3. **十项具体问题答案（3.1–3.10）**：[3-specific-questions.md](3-specific-questions.md)
4. **在途工作核对（开始与结束各一次）**：见下文 [4. 在途工作核对](#4-在途工作核对)
5. **纯 Python 探针与原始输出**：[probes/verify_protocol_logic.py](probes/verify_protocol_logic.py)、[probes/verify_protocol_logic.out.txt](probes/verify_protocol_logic.out.txt)
6. **原始 `git diff` 输出**：见 [Files](#files) 中的 `diffs/*`

## 4. 在途工作核对

检索范围：`allenai/vla-evaluation-harness` 中 `2026-12-01` 之后创建或更新、提及 `RoboDojo`、`Verified`、`c3af1ac`、`d419d61` 或 `bump` 的全部 issue 与 PR（含 open、closed、merged）。

- **第一次核对时间（开始）**：`2026-12-18T19:15:00Z`
- **第二次核对时间（结束）**：`2026-12-18T19:50:19Z`
- **停止条件核查结果**：两次核对均未发现将 RoboDojo 升级到 Verified 或更新版本的 issue 或 PR。

两次核对命中的全部条目如下（两次结果一致）：

| 类型与编号 | 标题 | 状态 | 创建 / 更新时间 (UTC) | 命中关键词与关联说明 | 链接 |
| --- | --- | --- | --- | --- | --- |
| PR 239 | `feat(leaderboard): collect the scores papers report per model, across papers` | `MERGED` | `2026-12-01T11:02:54Z` / `2026-12-01T11:07:19Z` | 命中 `RoboDojo` 与 `Verified`；仅更新 `leaderboard/benchmarks/robodojo.md` 论文报告分数表，不涉及评测协议、pin 或 adapter。 | `https://github.com/allenai/vla-evaluation-harness/pull/239` |
| PR 253 | `fix(protocol): preserve single-channel PNG image shape` | `MERGED` | `2026-12-18T17:26:13Z` / `2026-12-18T17:35:06Z` | 命中 PR 正文英文单词 `Verified`；为通用 PNG 单通道解码修复，与 RoboDojo 无关。 | `https://github.com/allenai/vla-evaluation-harness/pull/253` |

（`2026-12-01` 之前的相邻背景条目，未在 `2026-12-01` 后更新：PR 226 `MERGED` `2026-11-27` 将 RoboDojo 固定到 `c3af1ac`；issue 229 `OPEN` `2026-11-28` 多视角分文件录制讨论提及 RoboDojo；PR 231 `MERGED` `2026-11-29` `head+wrists` 拼帧录制；PR 234 `MERGED` `2026-11-29` RoboDojo 具名配置项。）

## Environment

- Host: macOS 27.3 (`BuildVersion 26C62`), `arm64`
- Toolchain: `git 2.56.1`, `gh 2.108.0`, `Python 3.11.16` (`uv` `.venv`), no Isaac Sim / Isaac Lab installed or executed

## Commands run

```bash
# Branch creation from main (50ae01c2255aba17b60672fc2b752e747b516ee6)
git switch -c review/robodojo-verified-sync main

# Detached inspection worktrees without LFS smudge
mkdir -p /tmp/robodojo-audit
GIT_LFS_SKIP_SMUDGE=1 git clone --no-checkout https://github.com/RoboDojo-Benchmark/RoboDojo.git /tmp/robodojo-audit/RoboDojo
git -C /tmp/robodojo-audit/RoboDojo worktree add --detach /tmp/robodojo-audit/wt-c3af1ac c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921
git -C /tmp/robodojo-audit/RoboDojo worktree add --detach /tmp/robodojo-audit/wt-d419d61 d419d611ff7c5541be986c43e63420fa70e792c8
git -C /tmp/robodojo-audit/RoboDojo ls-tree c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921 XPolicyLab
git -C /tmp/robodojo-audit/RoboDojo ls-tree d419d611ff7c5541be986c43e63420fa70e792c8 XPolicyLab

GIT_LFS_SKIP_SMUDGE=1 git clone --no-checkout https://github.com/XPolicyLab/XPolicyLab.git /tmp/robodojo-audit/XPolicyLab
git -C /tmp/robodojo-audit/XPolicyLab worktree add --detach /tmp/robodojo-audit/xpl-5d0be14 5d0be1499634d3176258c8f2e31f5fe816497b0a
git -C /tmp/robodojo-audit/XPolicyLab worktree add --detach /tmp/robodojo-audit/xpl-e17e8b0 e17e8b0934d193374a1aa16d90c9f0c64ca46d2e
git -C /tmp/robodojo-audit/XPolicyLab worktree add --detach /tmp/robodojo-audit/xpl-fe71eb5 fe71eb54675cef495fea817a637386a4f4529153

# Raw diff generation
git -C /tmp/robodojo-audit/RoboDojo diff --stat c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921..d419d611ff7c5541be986c43e63420fa70e792c8 > review/issue-robodojo-verified/diffs/robodojo_c3af1ac_d419d61.stat.txt
git -C /tmp/robodojo-audit/RoboDojo diff c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921..d419d611ff7c5541be986c43e63420fa70e792c8 -- src/eval_client env/seed_manager env/reward_manager/reward_manager.py > review/issue-robodojo-verified/diffs/robodojo_eval_client_seed_reward.diff
git -C /tmp/robodojo-audit/RoboDojo diff c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921..d419d611ff7c5541be986c43e63420fa70e792c8 -- task/RoboDojo/tasks > review/issue-robodojo-verified/diffs/robodojo_tasks.diff
git -C /tmp/robodojo-audit/RoboDojo diff c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921..d419d611ff7c5541be986c43e63420fa70e792c8 -- env/environment env/planner_manager env/robot_manager env/scene_manager/layout_manager.py env/scene_manager/objects/fluid.py > review/issue-robodojo-verified/diffs/robodojo_env_physics_control.diff
git -C /tmp/robodojo-audit/XPolicyLab diff --stat 5d0be1499634d3176258c8f2e31f5fe816497b0a..e17e8b0934d193374a1aa16d90c9f0c64ca46d2e > review/issue-robodojo-verified/diffs/xpolicylab_5d0be14_e17e8b0.stat.txt
git -C /tmp/robodojo-audit/XPolicyLab diff fe71eb54675cef495fea817a637386a4f4529153..5d0be1499634d3176258c8f2e31f5fe816497b0a -- policy/Pi_05
git -C /tmp/robodojo-audit/XPolicyLab diff 5d0be1499634d3176258c8f2e31f5fe816497b0a..e17e8b0934d193374a1aa16d90c9f0c64ca46d2e -- client_server utils policy/Pi_05 > review/issue-robodojo-verified/diffs/xpolicylab_relevant.diff

# Pure-Python verification probe
.venv/bin/python review/issue-robodojo-verified/probes/verify_protocol_logic.py > review/issue-robodojo-verified/probes/verify_protocol_logic.out.txt

# End-of-round in-flight check
for kw in RoboDojo Verified c3af1ac d419d61 bump; do
  gh search issues --repo allenai/vla-evaluation-harness "$kw" --updated ">=2026-12-01" --json number,title,state,url,createdAt,updatedAt
  gh search prs --repo allenai/vla-evaluation-harness "$kw" --updated ">=2026-12-01" --json number,title,state,url,createdAt,updatedAt
done
```

## Deviations from the handoff

- Temporary clones of `RoboDojo-Benchmark/RoboDojo` and `XPolicyLab/XPolicyLab` were created under `/tmp/robodojo-audit/` with `GIT_LFS_SKIP_SMUDGE=1 --no-checkout` and detached worktrees so LFS asset blobs were not fetched.
- During construction of `probes/verify_protocol_logic.py`, three helper calls in the probe script were adjusted before generating `probes/verify_protocol_logic.out.txt` (`RewardManager.initialize` + `score_mode="by_count"`, `rubrics.extract_criterion_ids`, `cli_common.add_judge_api_args` / `add_eval_args` + `DEFAULT_HF_REPO_ID`). Execution did not stop.

## Anomalies (observed, not explained)

- `src/vla_eval/benchmarks/robodojo/benchmark.py` line 20 cites `eval_env.py:674-717` for upstream's resume manifest in `c3af1ac`; in `c3af1ac`, `resume_manifest_path` and `persist_resume_manifest` occupy lines `653-710` (and `__init__` loading occupies `140-175`), while lines `711-723` are `_check_physx_broken_envs`.
- In `d419d61` `src/eval_client/eval_env.py`, `setup_scene` (`L309-L310`) and `_align_layout_success` (`L779-L780`) add unstable layout IDs to `self.unstable_seeds`, whereas mid-episode `mark_env_unstable` (`L541-L551`) adds `env_idx` to `self.unstable_envs` without updating `self.unstable_seeds` until `_commit_batch` (`L963-L967`).

## Not done

- Drafting or opening the upstream GitHub issue (excluded by handoff: "issue 不在这一轮写" / "不发任何公开内容").
- Running Isaac Sim / Isaac Lab simulations (excluded by handoff: "不安装 Isaac Sim 或 Isaac Lab，也不尝试运行仿真").
- Pushing `review/robodojo-verified-sync` to any remote (excluded by handoff: "不推送").

## Files

| Path | Purpose | sha256 |
| --- | --- | --- |
| [`handoff.md`](handoff.md) | Verbatim handoff prompt | `8fa004f26dbc4e71e2179f2a595d2a456f1a47801dce9c871a9a6c6b549144e5` |
| [`1-rule-comparison.md`](1-rule-comparison.md) | Deliverable 1: docstring anchor audit & 22-row rule comparison table | `5558f0ac2ce6fe499ad31f6ab22ec178598bc8d77fcc4bd0ce7e1be0f93f8d65` |
| [`2-unreplicated-scoring-changes.md`](2-unreplicated-scoring-changes.md) | Deliverable 2: unreplicated upstream changes altering scoring/success | `dfcc9d4939f02d041fc722e69a927f0cbf5abbc4daf42fc16e49c092f179a7d7` |
| [`3-specific-questions.md`](3-specific-questions.md) | Deliverable 3: answers & code locations for questions 3.1–3.10 | `97f17e6a81c861aa8465b9e8636d2e2f9adac8fb674798aa39b9d339865f67d3` |
| [`probes/verify_protocol_logic.py`](probes/verify_protocol_logic.py) | Pure-Python probe exercising `SeedManager`, `RewardManager`, PhysX rerun, `vlm_rubric`, `check_assets_version` | `ab12f097d9798db800b503a481f13177b3bd3c9ad51e3e44cf41db1da7111763` |
| [`probes/verify_protocol_logic.out.txt`](probes/verify_protocol_logic.out.txt) | Raw stdout output from `verify_protocol_logic.py` | `23ca29178ae23e031cb423179a525ba766c9493c0483b163cd22b176c3ee1c81` |
| [`diffs/robodojo_c3af1ac_d419d61.stat.txt`](diffs/robodojo_c3af1ac_d419d61.stat.txt) | `git diff --stat c3af1ac..d419d61` in RoboDojo | `b8d75c1f1581e69f68c97c1b617a97eb6873bf9a008d19a2971d24fd260e89e5` |
| [`diffs/robodojo_eval_client_seed_reward.diff`](diffs/robodojo_eval_client_seed_reward.diff) | Raw diff of `src/eval_client`, `env/seed_manager`, `env/reward_manager/reward_manager.py` | `42fe6f578669ee895ddae9c395419342f6f362b87988ab93bd1b20b1772551a4` |
| [`diffs/robodojo_tasks.diff`](diffs/robodojo_tasks.diff) | Raw diff of `task/RoboDojo/tasks` (`c3af1ac..d419d61`) | `6f05895256b5cbf6af9a4d3e699b88605a141129538194c274d1d1efa4f5c416` |
| [`diffs/robodojo_env_physics_control.diff`](diffs/robodojo_env_physics_control.diff) | Raw diff of `env/environment`, `env/planner_manager`, `env/robot_manager`, `layout_manager.py`, `fluid.py` | `2b959c7a71a8e12890f4d90a4f07528cd807f40bb675725528466f688bb855b1` |
| [`diffs/xpolicylab_5d0be14_e17e8b0.stat.txt`](diffs/xpolicylab_5d0be14_e17e8b0.stat.txt) | `git diff --stat 5d0be14..e17e8b0` in XPolicyLab | `b216b3ef7f666e542f36e0a4eace2aebe20e17afc9c91f0bdd1dd5cc2c09ae9d` |
| [`diffs/xpolicylab_relevant.diff`](diffs/xpolicylab_relevant.diff) | Raw diff of `client_server`, `utils`, `policy/Pi_05` in XPolicyLab (`5d0be14..e17e8b0`) | `168c02816aae6f2fc90af14f1e398febfc90c80d6810ac9ea2567cfe6fccf4a3` |
