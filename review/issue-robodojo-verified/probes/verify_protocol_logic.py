#!/usr/bin/env python3
"""Pure-Python probes comparing RoboDojo c3af1ac vs d419d61 vs vla-eval adapter logic.

Exercises the upstream Python modules directly from detached git worktrees of
RoboDojo c3af1ac6ad7302c0c09d17f4b050fd3a5c68c921 and
d419d611ff7c5541be986c43e63420fa70e792c8 without importing Isaac Sim or Isaac Lab.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import tempfile
import types
from pathlib import Path
from typing import Any


def _load_module_isolated(module_name: str, file_path: Path, extra_modules: dict[str, types.ModuleType]) -> Any:
    """Load a single Python file with controlled stub modules in sys.modules."""
    saved: dict[str, Any] = {}
    sentinel = object()
    for name, mod in extra_modules.items():
        saved[name] = sys.modules.get(name, sentinel)
        sys.modules[name] = mod
    try:
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.modules.pop(module_name, None)
        for name, prev in saved.items():
            if prev is sentinel:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = prev


def _make_seed_stubs(assets_path: Path) -> dict[str, types.ModuleType]:
    env_pkg = types.ModuleType("env")
    global_cfg = types.ModuleType("env.global_configs")
    global_cfg.ASSETS_PATH = str(assets_path)  # type: ignore[attr-defined]
    global_cfg.BENCHMARK = "RoboDojo"  # type: ignore[attr-defined]

    utils_pkg = types.ModuleType("utils")
    load_file = types.ModuleType("utils.load_file")
    load_file.load_json = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # type: ignore[attr-defined]

    return {
        "env": env_pkg,
        "env.global_configs": global_cfg,
        "utils": utils_pkg,
        "utils.load_file": load_file,
    }


def _make_reward_stubs() -> dict[str, types.ModuleType]:
    import copy

    class StubFuncParser:
        def __init__(self, num_envs: int) -> None:
            self.num_envs = num_envs
            self.env: Any = None
            self.values: dict[tuple[str, int], float] = {}

        def initialize(self, env: Any) -> None:
            self.env = env

        def reset(self) -> None:
            pass

        def init_state(self) -> None:
            pass

        def _check_env_success(self, env_idx: int) -> bool:
            return bool(self.env.success[env_idx]) if self.env is not None else True

        def reset_contact_eval_window(self, env_idx_list: Any = None) -> None:
            pass

        def prepare_contact_eval_window(self, env_idx_list: Any = None) -> None:
            pass

        def commit_contact_eval_window(self, env_idx_list: Any = None) -> None:
            pass

        def __getattr__(self, name: str) -> Any:
            def _pred(args: dict[str, Any]) -> float:
                key = args.get("key", name)
                env_idx = int(args["env_idx"])
                return float(self.values.get((str(key), env_idx), 0.0))

            return _pred

    env_pkg = types.ModuleType("env")
    rm_pkg = types.ModuleType("env.reward_manager")
    fp_mod = types.ModuleType("env.reward_manager.func_parser")
    fp_mod.Func_Parser = StubFuncParser  # type: ignore[attr-defined]

    utils_pkg = types.ModuleType("utils")
    tf_mod = types.ModuleType("utils.transformer")

    def safe_deepcopy_keep_callable(obj: Any) -> Any:
        if callable(obj):
            return obj
        if isinstance(obj, dict):
            return {k: safe_deepcopy_keep_callable(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [safe_deepcopy_keep_callable(x) for x in obj]
        if isinstance(obj, tuple):
            return tuple(safe_deepcopy_keep_callable(x) for x in obj)
        return copy.deepcopy(obj)

    tf_mod.safe_deepcopy_keep_callable = safe_deepcopy_keep_callable  # type: ignore[attr-defined]
    return {
        "env": env_pkg,
        "env.reward_manager": rm_pkg,
        "env.reward_manager.func_parser": fp_mod,
        "utils": utils_pkg,
        "utils.transformer": tf_mod,
    }


def probe_seed_manager(c3_dir: Path, d4_dir: Path) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        assets = Path(tmp) / "Assets"
        layout_dir = assets / "Eval_Layout" / "RoboDojo" / "arx_x5" / "0"
        layout_dir.mkdir(parents=True)
        for idx in range(5):
            (layout_dir / f"stack_blocks_{idx}.json").write_text(json.dumps({"id": idx}), encoding="utf-8")

        stubs = _make_seed_stubs(assets)
        sm_c3 = _load_module_isolated("sm_c3", c3_dir / "env/seed_manager/seed_manager.py", stubs).SeedManager
        sm_d4 = _load_module_isolated("sm_d4", d4_dir / "env/seed_manager/seed_manager.py", stubs).SeedManager

        cfg = {"num_envs": 3, "task_name": "stack_blocks", "config_name": "arx_x5", "seed": 0}

        # 1. max_count=None tail padding (5 layouts, num_envs=3 -> round 2 has 2 real layouts)
        m_c3_nomax = sm_c3(cfg)
        m_c3_nomax.init_eval()
        r1_c3_nomax = m_c3_nomax.get_seeds(max_count=None)
        m_c3_nomax.eval_step()
        r2_c3_nomax = m_c3_nomax.get_seeds(max_count=None)

        m_d4_nomax = sm_d4(cfg)
        m_d4_nomax.init_eval()
        r1_d4_nomax = m_d4_nomax.get_seeds(max_count=None)
        m_d4_nomax.eval_step()
        r2_d4_nomax = m_d4_nomax.get_seeds(max_count=None)

        # 2. max_count=eval_num - eval_time (as main.py calls get_seeds)
        m_c3_max = sm_c3(cfg)
        m_c3_max.init_eval()
        r1_c3_max = m_c3_max.get_seeds(max_count=5)
        m_c3_max.eval_step()
        r2_c3_max = m_c3_max.get_seeds(max_count=2)

        m_d4_max = sm_d4(cfg)
        m_d4_max.init_eval()
        r1_d4_max = m_d4_max.get_seeds(max_count=5)
        m_d4_max.eval_step()
        r2_d4_max = m_d4_max.get_seeds(max_count=2)

        # 3. Resume filtering of unstable layouts
        m_c3_res = sm_c3(cfg)
        m_c3_res.init_eval(completed_layout_ids=[0], abandoned_layout_ids=[1])

        m_d4_res = sm_d4(cfg)
        m_d4_res.init_eval(completed_layout_ids=[0], abandoned_layout_ids=[1], unstable_layout_ids=[2])

        return {
            "max_count_none": {
                "c3af1ac_round1": r1_c3_nomax,
                "c3af1ac_round2_tail": r2_c3_nomax,
                "d419d61_round1": r1_d4_nomax,
                "d419d61_round2_tail": r2_d4_nomax,
            },
            "max_count_bounded": {
                "c3af1ac_round1": r1_c3_max,
                "c3af1ac_round2_tail": r2_c3_max,
                "d419d61_round1": r1_d4_max,
                "d419d61_round2_tail": r2_d4_max,
            },
            "resume_seed_list": {
                "c3af1ac_after_completed0_abandoned1": m_c3_res.seed_list,
                "d419d61_after_completed0_abandoned1_unstable2": m_d4_res.seed_list,
            },
        }


def probe_reward_manager_get_score(c3_dir: Path, d4_dir: Path) -> dict[str, Any]:
    stubs = _make_reward_stubs()
    rm_c3_cls = _load_module_isolated("rm_c3", c3_dir / "env/reward_manager/reward_manager.py", stubs).RewardManager
    rm_d4_cls = _load_module_isolated("rm_d4", d4_dir / "env/reward_manager/reward_manager.py", stubs).RewardManager

    class DummyEnv:
        def __init__(self, num_envs: int) -> None:
            self.num_envs = num_envs
            self.success = [True] * num_envs
            self.end_flag = [False] * num_envs

    def _setup(cls: Any) -> tuple[Any, DummyEnv]:
        rm = cls(2)
        env = DummyEnv(2)
        rm.initialize(env)
        # Task checks: main check requires "goal", process score has 2 stages: [50, 100]
        rm.check([("goal_pred", {"key": "goal"})])
        rm.score(
            [[("stage1_pred", {"key": "s1"})], [("stage2_pred", {"key": "s2"})]],
            [50, 100],
            score_mode="by_count",
        )
        return rm, env

    # Case 1: Normal failed episode where s1 & s2 both fired (raw process tier = 100), but main check "goal" failed
    rm_d4_a, env_a = _setup(rm_d4_cls)
    rm_d4_a.func_parser.values = {("s1", 0): 1.0, ("s2", 0): 1.0, ("goal", 0): 0.0, ("s1", 1): 1.0, ("goal", 1): 1.0}
    rm_d4_a.step([0, 1])
    rm_d4_a.get_reward(final_check=True, env_idx_list=[0, 1])
    env_a.success = [False, True]
    no_arg_normal = rm_d4_a.get_score()
    with_arg_normal = rm_d4_a.get_score(reward_lst=[1.0 if s else 0.0 for s in env_a.success])

    # Case 2: _gated_score_lst is None (get_reward never ran) while s1 & s2 achieved and env.success[0] is False
    rm_d4_b, env_b = _setup(rm_d4_cls)
    rm_d4_b.func_parser.values = {("s1", 0): 1.0, ("s2", 0): 1.0}
    rm_d4_b.step([0])
    env_b.success = [False, False]
    no_arg_ungated = rm_d4_b.get_score()
    with_arg_ungated = rm_d4_b.get_score(reward_lst=[1.0 if s else 0.0 for s in env_b.success])

    # Case 3: External success mutation after get_reward cached reward=1.0 (e.g., harness model error on slot 0 sets
    # env.success[0]=False after slot 0 had reached 100, OR truncated before final_check while env.success sentinel=True)
    rm_d4_c, env_c = _setup(rm_d4_cls)
    rm_d4_c.func_parser.values = {("s1", 0): 1.0, ("s2", 0): 1.0, ("goal", 0): 0.0}
    rm_d4_c.step([0])
    # Suppose step loop ran get_reward(final_check=False) -> cached reward 0.0 -> _gated_score_lst[0] = 50.0,
    # while env.success[0] is still the initial True sentinel (if truncated without final_check and without end_flag gate):
    rm_d4_c.get_reward(final_check=False, env_idx_list=[0])
    no_arg_sentinel = rm_d4_c.get_score()
    with_arg_raw_success = rm_d4_c.get_score(reward_lst=[1.0 if s else 0.0 for s in env_c.success])
    with_arg_adapter_success = rm_d4_c.get_score(
        reward_lst=[1.0 if (env_c.end_flag[i] and env_c.success[i]) else 0.0 for i in range(2)]
    )

    # Case 4: Score state or env.success changes AFTER last get_reward covering env 0
    # Subcase 4a: rm.step([0]) advances score_completed_count after last get_reward (e.g. if get_reward wasn't re-run on slot 0)
    rm_d4_d, env_d4_d = _setup(rm_d4_cls)
    rm_d4_d.func_parser.values = {("s1", 0): 1.0, ("goal", 0): 0.0}
    rm_d4_d.step([0])
    rm_d4_d.get_reward(final_check=False, env_idx_list=[0])
    cached_before_step2 = list(rm_d4_d.get_score())
    # Now s1 was achieved (50), suppose another rm.step([0]) achieves a non-100 tier or s2 without get_reward([0]):
    rm_d4_e = rm_d4_cls(2)
    env_d4_e = DummyEnv(2)
    rm_d4_e.initialize(env_d4_e)
    rm_d4_e.check([("goal_pred", {"key": "goal"})])
    rm_d4_e.score(
        [[("s1", {"key": "s1"})], [("s2", {"key": "s2"})], [("s3", {"key": "s3"})]],
        [30, 60, 100],
        score_mode="by_count",
    )
    rm_d4_e.func_parser.values = {("s1", 0): 1.0}
    rm_d4_e.step([0])
    rm_d4_e.get_reward(final_check=False, env_idx_list=[0])  # caches 30.0 for env 0
    rm_d4_e.func_parser.values = {("s1", 0): 1.0, ("s2", 0): 1.0}
    rm_d4_e.step([0])  # env 0 advances to 60.0, but suppose get_reward only runs on [1] (e.g. mark_env_unstable / end_flag)
    rm_d4_e.get_reward(final_check=False, env_idx_list=[1])
    env_d4_e.success = [False, False]
    no_arg_stale_cache = list(rm_d4_e.get_score())
    with_arg_live_recompute = list(rm_d4_e.get_score(reward_lst=[0.0, 0.0]))

    # Subcase 4b: env 0 succeeded at step 1 (100 tier cached with reward=1.0), then external caller mutates env.success[0]=False
    rm_d4_f, env_d4_f = _setup(rm_d4_cls)
    rm_d4_f.func_parser.values = {("s1", 0): 1.0, ("s2", 0): 1.0, ("goal", 0): 1.0}
    rm_d4_f.step([0])
    rm_d4_f.get_reward(final_check=False, env_idx_list=[0])  # caches 100.0 for env 0
    env_d4_f.success[0] = False  # e.g. benchmark.py:478 when harness drops a slot
    no_arg_after_drop = list(rm_d4_f.get_score())
    with_arg_after_drop = list(rm_d4_f.get_score(reward_lst=[1.0 if s else 0.0 for s in env_d4_f.success]))

    return {
        "case1_normal_fail_at_100_tier": {
            "get_score_no_arg": no_arg_normal,
            "get_score_with_reward_lst": with_arg_normal,
        },
        "case2_get_reward_never_called": {
            "get_score_no_arg": no_arg_ungated,
            "get_score_with_reward_lst": with_arg_ungated,
        },
        "case3_unended_env_with_initial_success_sentinel": {
            "get_score_no_arg": no_arg_sentinel,
            "get_score_with_raw_env_success": with_arg_raw_success,
            "get_score_with_end_flag_and_success": with_arg_adapter_success,
        },
        "case4a_step_after_last_get_reward_for_slot": {
            "cached_before_step2": cached_before_step2,
            "get_score_no_arg_stale_cache": no_arg_stale_cache,
            "get_score_with_reward_lst_live": with_arg_live_recompute,
        },
        "case4b_external_success_false_after_cached_100": {
            "get_score_no_arg": no_arg_after_drop,
            "get_score_with_reward_lst": with_arg_after_drop,
        },
    }


def probe_physx_and_exception_paths() -> dict[str, Any]:
    """Verify PhysX rerun assembly & non-PhysX exception accounting across c3af1ac, d419d61, and adapter."""
    # Scenario A: 2-slot env, round seeds=[10, 11], queue=[12].
    # Slot 0 (seed 10) failed to settle in setup_scene (unstable_seeds={10}, unstable_envs={0}).
    # Slot 1 (seed 11) broke PhysX mid-round (broken_envs={1}).
    num_envs = 2
    current_env_seed_map = {0: 10, 1: 11}
    unstable_seeds = {10}
    broken_raw = {1}

    # c3af1ac main.py:407-417 (replacements=[12])
    c3_new_batch = [None] * num_envs
    for env_idx, seed in current_env_seed_map.items():
        if env_idx not in broken_raw:
            c3_new_batch[env_idx] = seed
    c3_new_batch[1] = 12

    # d419d61 main.py:453-465 (replacements=[12])
    d4_new_batch = [None] * num_envs
    for env_idx, seed in current_env_seed_map.items():
        if env_idx not in broken_raw and seed not in unstable_seeds:
            d4_new_batch[env_idx] = seed
    d4_new_batch[1] = 12

    # Adapter benchmark.py:534-541 (queue=[12])
    seeds = [10, 11]
    ad_broken = {i for i in broken_raw if i < num_envs and seeds[i] is not None}
    ad_rerun = [None if i in ad_broken else s for i, s in enumerate(seeds)]
    ad_rerun[1] = 12

    # Scenario B: Same as Scenario A, except queue=[] (no replacements left!)
    d4_empty_q_batch = [None] * num_envs
    for env_idx, seed in current_env_seed_map.items():
        if env_idx not in broken_raw and seed not in unstable_seeds:
            d4_empty_q_batch[env_idx] = seed
    d4_empty_q_retry = sum(1 for s in d4_empty_q_batch if s is not None) > 0

    ad_empty_q_rerun_raw = [None if i in ad_broken else s for i, s in enumerate(seeds)]
    ad_empty_q_rerun = ad_empty_q_rerun_raw if any(s is not None for s in ad_empty_q_rerun_raw) else None

    # Scenario C: Partial tail round seeds=[48, None], queue=[], inactive slot 1 reports broken_envs={1}
    tail_map = {0: 48}
    tail_seeds = [48, None]
    inact_broken = {1}
    c3_inact_batch = [48, None]  # c3af1ac main.py:374/409-416 keeps slot 0 -> real_remaining=1 -> retry_round=True!
    d4_active_bad = sorted(i for i in inact_broken if i in tail_map)
    ad_inact_broken = {i for i in inact_broken if i < num_envs and tail_seeds[i] is not None}

    # Scenario D: Non-PhysX exception accounting in d419d61 record_batch_failure vs c3af1ac vs adapter
    # Round of num_envs=4, seeds=[10, 11, 12, None] -> current_env_seed_map={0: 10, 1: 11, 2: 12}
    # Slot 0 (seed 10) failed stability in setup_scene -> unstable_envs={0}, unstable_seeds={10}.
    # Policy returns invalid action dict -> ValueError raised in take_action_batch.
    rbf_seed_map = {0: 10, 1: 11, 2: 12}
    rbf_unstable_envs = {0}
    rbf_failed_envs = [(idx, seed) for idx, seed in rbf_seed_map.items() if idx not in rbf_unstable_envs]
    rbf_records = [
        {"layout_id": int(seed), "success": False, "score": 0.0, "error": "ValueError: invalid action"}
        for _, seed in rbf_failed_envs
    ]

    return {
        "scenario_a_slot0_unstable_slot1_broken_queue_has_12": {
            "c3af1ac_new_batch": c3_new_batch,
            "d419d61_new_batch": d4_new_batch,
            "adapter_rerun": ad_rerun,
        },
        "scenario_b_slot0_unstable_slot1_broken_queue_empty": {
            "d419d61_new_batch": d4_empty_q_batch,
            "d419d61_retry_round": d4_empty_q_retry,
            "adapter_self_rerun": ad_empty_q_rerun,
        },
        "scenario_c_inactive_none_slot_broken": {
            "c3af1ac_new_batch_infinite_retry": c3_inact_batch,
            "d419d61_active_bad": d4_active_bad,
            "adapter_filtered_broken": sorted(ad_inact_broken),
            "adapter_falls_through_to_failed_resets": len(ad_inact_broken) == 0,
        },
        "scenario_d_record_batch_failure_on_value_error": {
            "c3af1ac_counted_records": [],
            "d419d61_counted_records": rbf_records,
            "d419d61_fail_nums_delta": len(rbf_records),
            "adapter_result": "EpisodeSkipped(layout_ids=[10, 11, 12]), _failed_resets += 1",
        },
    }


def probe_vlm_rubric_and_assets(d4_dir: Path) -> dict[str, Any]:
    sys.path.insert(0, str(d4_dir))
    try:
        from src.vlm_rubric import cli_common, judge, media, result_store, rubrics
        import inspect

        tasks = rubrics.configured_rubric_tasks()
        task_details = {
            t: {
                "is_completion_rubric": t in rubrics.COMPLETION_RUBRICS,
                "criterion_ids": rubrics.extract_criterion_ids(rubrics.get_task_rubric(t)),
            }
            for t in tasks
        }

        parser = argparse.ArgumentParser()
        cli_common.add_judge_api_args(parser)
        cli_common.add_eval_args(parser)
        cli_defaults = vars(parser.parse_args([]))
        eval_run_sig = inspect.signature(judge.evaluate_run)

        # Exercise _final_decision truth table across procedural vs completion rubrics
        decisions = {
            "procedural_sim_success_rubric_pass": result_store._final_decision(
                {"success": True, "score": 1.0},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "pass", "violation_detected": False},
                require_three_view=True,
                task="align_blocks",
            ),
            "procedural_sim_success_rubric_fail_no_violation": result_store._final_decision(
                {"success": True, "score": 1.0},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "fail", "violation_detected": False},
                require_three_view=True,
                task="align_blocks",
            ),
            "procedural_sim_success_rubric_uncertain": result_store._final_decision(
                {"success": True, "score": 1.0},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "uncertain", "violation_detected": False},
                require_three_view=True,
                task="align_blocks",
            ),
            "procedural_sim_fail_partial_rubric_fail_no_violation": result_store._final_decision(
                {"success": False, "score": 0.6},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "fail", "violation_detected": False},
                require_three_view=True,
                task="align_blocks",
            ),
            "procedural_sim_fail_partial_rubric_fail_with_violation": result_store._final_decision(
                {"success": False, "score": 0.6},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "fail", "violation_detected": True},
                require_three_view=True,
                task="align_blocks",
            ),
            "completion_sim_success_rubric_pass": result_store._final_decision(
                {"success": True, "score": 1.0},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "pass", "violation_detected": False},
                require_three_view=True,
                task="pour_by_language",
            ),
            "completion_sim_success_rubric_fail_no_violation": result_store._final_decision(
                {"success": True, "score": 1.0},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "fail", "violation_detected": False},
                require_three_view=True,
                task="pour_by_language",
            ),
            "completion_sim_success_rubric_uncertain": result_store._final_decision(
                {"success": True, "score": 1.0},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "uncertain", "violation_detected": False},
                require_three_view=True,
                task="pour_by_language",
            ),
            "completion_sim_fail_partial_rubric_fail_no_violation": result_store._final_decision(
                {"success": False, "score": 0.5},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "fail", "violation_detected": False},
                require_three_view=True,
                task="pour_by_language",
            ),
            "completion_sim_fail_partial_rubric_fail_with_violation": result_store._final_decision(
                {"success": False, "score": 0.5},
                {"judge_status": "completed", "camera_mode": "three_view", "verdict": "fail", "violation_detected": True},
                require_three_view=True,
                task="pour_by_language",
            ),
        }

        video_samples = [
            "episode_0000000_cam_head_success.mp4",
            "episode_0000000_cam_left_wrist_success.mp4",
            "episode_0000000_cam_right_wrist_success.mp4",
            "task0000_ep0000_success.mp4",
        ]
        video_matches = {
            name: (media.VIDEO_RE.match(name).groupdict() if media.VIDEO_RE.match(name) else None)
            for name in video_samples
        }

        check_assets_mod = _load_module_isolated(
            "check_assets_version",
            d4_dir / "scripts/internal/check_assets_version.py",
            {},
        )

        return {
            "configured_rubric_task_count": len(tasks),
            "configured_rubric_tasks": tasks,
            "completion_rubric_tasks": sorted(rubrics.COMPLETION_RUBRICS),
            "task_details": task_details,
            "cli_skip_update_on_error_default": cli_defaults["skip_update_on_error"],
            "evaluate_run_skip_update_on_error_default": eval_run_sig.parameters["skip_update_on_error"].default,
            "cli_defaults_subset": {
                k: cli_defaults[k]
                for k in ("sample_fraction", "view_policy", "max_tokens", "timeout", "only_sim_success", "skip_update_on_error")
            },
            "final_decision_matrix": decisions,
            "video_filename_regex_matches": video_matches,
            "check_assets_defaults": {
                "DEFAULT_HF_ENDPOINT": check_assets_mod.DEFAULT_HF_ENDPOINT,
                "DEFAULT_HF_REPO_ID": check_assets_mod.DEFAULT_HF_REPO_ID,
                "DEFAULT_HF_REVISION": check_assets_mod.DEFAULT_HF_REVISION,
                "VERSION_FILENAME": check_assets_mod.VERSION_FILENAME,
            },
        }
    finally:
        sys.path.remove(str(d4_dir))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--c3af1ac-dir", type=Path, default=Path("/tmp/robodojo-audit/wt-c3af1ac"))
    parser.add_argument("--d419d61-dir", type=Path, default=Path("/tmp/robodojo-audit/wt-d419d61"))
    args = parser.parse_args()

    report = {
        "seed_manager": probe_seed_manager(args.c3af1ac_dir, args.d419d61_dir),
        "reward_manager_get_score": probe_reward_manager_get_score(args.c3af1ac_dir, args.d419d61_dir),
        "physx_and_exception_paths": probe_physx_and_exception_paths(),
        "vlm_rubric_and_assets": probe_vlm_rubric_and_assets(args.d419d61_dir),
    }
    print(json.dumps(report, indent=2, sort_keys=False))


if __name__ == "__main__":
    main()
