# AI2 vla-evaluation-harness × RoboDojo Verified：协议分歧静态清点

## 目标

allenai/vla-evaluation-harness（下称 harness）在 `docs/benchmarks.md` 把 RoboDojo 列为 1-tier，规则是跟踪上游，协议修复和复现优先。harness 在 PR 226 把 RoboDojo 固定在 `c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921`（pin 写在哪个文件请自己确认）。这个 commit 恰好是 RoboDojo PR 96 的 base。PR 96 即 "RoboDojo Verified"，2026-12-01 合入，新增约 1.1 万行。之后 PR 104、108、113、115 又改了计分。

harness 的 RoboDojo adapter（`src/vla_eval/benchmarks/robodojo/benchmark.py`）不跑上游 `main.py` 的循环，而是逐条复刻它的行为。模块 docstring 把每条计分、跳过、恢复规则都锚定到 `c3af1ac` 的行号上。

这一轮要产出一份事实清单。它回答：如果 harness 把 pin 升到 `d419d611ff7c5541be986c43e63420fa70e792c8`，哪些行为会自动跟着变，哪些要改 adapter 才会变；每处变化影响的是"哪些 episode 计入分母"、"单个 episode 得几分"，还是只影响运行控制。之后会用这份清单起草一个上游 issue，格式参照 harness issue 209：逐条列出分歧，两侧都给出代码位置。issue 不在这一轮写。

## 范围

- 只做读代码的分析。harness 用执行时的 `main`，记录它的 SHA；如果 `src/vla_eval/benchmarks/robodojo/` 或 RoboDojo 镜像的 Dockerfile 在 `50ae01c` 之后有改动，把这些改动列出来。
- RoboDojo 对比 `c3af1ac` 和 `d419d61`。如果 RoboDojo 的 `main` 已经越过 `d419d61`，分析仍以 `d419d61` 为准，另外列出之后改到 `src/eval_client/`、`env/seed_manager/`、`env/reward_manager/`、`src/vlm_rubric/` 的 commit。
- 不安装 Isaac Sim 或 Isaac Lab，也不尝试运行仿真。能从 Isaac 依赖里抽出来的纯 Python 逻辑（比如 `seed_manager.get_seeds`、`record_batch_failure` 的计数），可以写小探针验证。
- 不发任何公开内容：不评论，不开 issue 或 PR，不推送。

## 要交付的事实

1. **规则对照表。** adapter 复刻的每条上游行为占一行。来源有两处：docstring 的每一条，以及 `_reset`、`_step`、`_end_round`、`_round_failed`、`resume`、`_build_env` 对上游的调用。每行写：
   - `c3af1ac`、`d419d61`、adapter 三处的代码位置（固定 SHA 的 GitHub permalink），以及各自的行为。
   - 这处变化影响哪一类，从下面六类里选：计入集合 / 单集分数 / 运行控制（中止、重启、resume）/ API（adapter 的调用在新版本会报错或含义改变）/ 未变 / 已收敛（新版本改成了 adapter 本来就有的做法）。
   - 升级 pin 后是自动继承，还是要改 adapter 才生效。
2. **adapter 没有复刻、但会改变计分的上游改动。** 比如 reward manager、任务检查、过程分。升级后，这些改动会通过 adapter 调用的原生方法自动进入 harness 的结果。按任务列出并给出代码位置。只列改变成功判定或分数的改动，纯重构不列。
3. **具体问题。** 每题给出答案和代码位置；答不了的写"静态无法判定"和原因。
   1. `reward_manager.get_score` 在两个 SHA 的签名和默认行为。adapter 不带参数调用，`d419d61` 的 `run_eval` 传入 `reward_lst`。对同一个 env，两种调用的结果能不能不同，在什么条件下不同。
   2. `current_env_seed_map` 在 `d419d61` 由哪里写入。adapter 绕过 `seed_manager.get_seeds`，直接调用 `env.reset(seed=seeds)`。新版本里依赖这张表的逻辑包括 `setup_scene` 的 unstable 过滤、`run_eval` 的 `batch_envs`、`record_batch_failure`、PhysX rerun。按 adapter 的调用方式，这些逻辑拿到的是什么。
   3. 核实 `run_eval` 计入的 env 集合是否从"reset 后仍在运行的 env"改成了"分配了 layout、且不是 unstable 的 env"。列出 reset 之后、策略循环之前，所有能把一个 env 置为结束的代码路径。再写 adapter 怎么处理这些 env：它目前跳过 reset 后不在运行的 slot。
   4. 初始 success 标志在哪里设置，`d419d61` 新加的 final_check 防的是哪条路径。adapter 的循环能不能走到这条路径，包括 harness 因 `DEFAULT_MAX_STEPS` 或模型错误提前结束 episode 的情况。
   5. 一轮抛出非 PhysX 异常时，`d419d61` 的 `main.py` 让哪些异常进 `record_batch_failure`，哪些算基础设施异常、直接中止。对同样的异常，adapter 的 `_round_failed` 怎么处理：`EpisodeSkipped`、`EnvUnusableError`，还是计入连续失败次数。
   6. PhysX broken 的处理。两边在三个点上有什么差异：是否只看活跃 slot，已经 unstable 的 seed 是否进 rerun，没有可处理的 seed 时是否推进。
   7. adapter 用到的每个 EvalEnv、monitor、seed_manager 接口，包括它覆盖的 `_stream_vision`、`save_video`、`WsModelClient`。逐个写：在 `d419d61` 是否存在，签名有没有变，是否新增了 adapter 没有设置的必要状态。
   8. assets 版本。`d419d61` 的 `check_assets_version.py` 检查什么，期望哪个 Hugging Face assets 版本，在 adapter 的启动路径上会不会触发。harness 的 Dockerfile 和 `configs/benchmarks/robodojo/README.md` 用的是哪个 assets 版本。
   9. RoboDojo 里 XPolicyLab 子模块在两个 SHA 的指针。harness 的 RoboDojo adapter 和 `configs/model_servers/robodojo_pi05/` 从 XPolicyLab 导入或依赖的东西，在两个指针之间有没有变。用 `git ls-tree` 取指针，再到 XPolicyLab 仓库对比相关文件。
   10. VLM rubric，逐项写：
       - 入口命令。
       - 输入：哪些视频、哪些视角、哪些结果文件。
       - 依赖的模型或 API，以及配置项。
       - 写回 `_result.json` 的字段、覆盖 success 和 score 的规则、`needs_review`，以及 `skip_update_on_error` 的默认值。
       - `d419d61` 有 rubric 的任务清单。
       - 默认评测路径（`scripts/robodojo.sh`、`scripts/eval_policy.sh`、结果汇总脚本）会不会自动调用它，还是只能手动跑。
       - 它要求的视频格式和 harness 录的视频格式是否一致。harness 把 head 和两个 wrist 相机拼成一帧录制。
4. **在途工作核对。** 开始和结束时各做一次。在 harness 里找 2026-12-01 之后提到 RoboDojo、Verified、`c3af1ac`、`d419d61` 或 bump 的 issue 和 PR，开着的、关掉的都算，附链接和状态。

## 容易判断错的地方

- adapter 有几处本来就没照搬 `c3af1ac`：最后一轮的空 slot 补 `None`，而 `c3af1ac` 补的是最后一个 layout；resume 时也不重试 unstable layout。`d419d61` 在这些点上向 adapter 靠拢了。这类记为"已收敛"，不要记成新的分歧。
- adapter 替换了上游的策略循环（`eval_one_episode` / `eval_one_episode_batch`）和 `main.py` 的外层循环，但直接调用原生的 `reset`、`take_action_batch`、`is_episode_end` 和 reward manager。前两者内部的改动，只在 adapter 复刻了对应行为时才相关；后几者内部的改动，升级后自动生效。第 1、2 项按这条分桶。
- docstring 的行号按 `c3af1ac` 写，先确认它们确实指向描述的代码。对不上的以代码为准，并在表里注明。
- PR 96 的大部分改动在任务、reward 和 rubric 上。阅读范围从 adapter 碰到的调用和计分路径出发，不要逐个文件总结整个 PR。
- 只写代码事实。哪些分歧重要、harness 该不该升级，不在这一轮回答。

## 记录方式

按 issue-branches skill 的约定，这一轮是 review-only stage。如果 `easyrev/vla-evaluation-harness` 的 fork 存在，就在它的本地 clone 上做，否则用 harness 的 clone。从执行时的 `main` 开分支 `review/robodojo-verified-sync`，材料放在 `review/issue-robodojo-verified/`，`<pure-ref>` 用分支起点的 `main` SHA。对照表和第 3 项的答案可以写在 README 里，也可以分文件、由 README 链接。原始的 `git diff` 输出、探针脚本和探针输出都要保留。

两个仓库的 PR 编号在 commit message 里写成 `PR 96` 这种纯文本。

## 完成标准

- 第 1 项每一行的三处位置都有 permalink（某一侧没有对应代码就写"无"），并且都有分类和"自动继承 / 需改 adapter"的标记。
- 第 3 项的十个问题，每个都有带代码位置的答案，或者写明"静态无法判定"和原因。
- 给出 `check_separation.sh` 和 `check_commit_refs.sh` 在最终 SHA 上的结果。
- 最终报告包括：用到的三个 SHA，分支名和它的 SHA（仅本地），两次在途工作核对的结果，偏离和没做完的部分。

## 停止条件

- 在途工作核对发现 harness 已经有把 RoboDojo 升级到 Verified 或更新版本的 issue 或 PR：记下链接，停止，报告。
- 任何一个固定的 SHA 拉不到：停止，报告。
