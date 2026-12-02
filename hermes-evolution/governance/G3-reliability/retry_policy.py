#!/usr/bin/env python3
"""
retry_policy.py — HEF Phase 2 G3 Reliability 重试/熔断封装

能力（大纲 §5.2.5 Recovery Manager + G3）：
  - 指数退避重试（base_delay * 2^n，带 jitter）
  - 重试次数上限
  - 熔断器（连续失败达到阈值则拒绝执行，防止雪崩）
  - 降级钩子（可选 fallback_fn）
  - 执行记录（写入审计日志）

用法：
  from retry_policy import with_retry, CircuitOpenError
  with_retry(lambda: flaky_call(), max_attempts=3, base_delay=0.2,
             circuit_threshold=5, audit=audit_logger)
"""
import json, os, time, random
from datetime import datetime, timezone

def now():
    return datetime.now(timezone.utc).isoformat()

class CircuitOpenError(RuntimeError):
    pass

class CircuitBreaker:
    def __init__(self, threshold=5, cooldown=30):
        self.threshold = threshold
        self.cooldown = cooldown
        self.consecutive_failures = 0
        self.opened_at = None
        self._state = "closed"

    def allow(self):
        if self._state != "open":
            return True
        if time.time() - self.opened_at >= self.cooldown:
            self._state = "half-open"
            return True
        return False

    def on_success(self):
        self.consecutive_failures = 0
        self._state = "closed"

    def on_failure(self):
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.threshold:
            self._state = "open"
            self.opened_at = time.time()

def with_retry(fn, max_attempts=3, base_delay=0.5, jitter=True,
                circuit=None, fallback_fn=None, audit=None, op="unknown"):
    """执行 fn；失败时指数退避重试；超限时可走 fallback；熔断打开则直接抛 CircuitOpenError。"""
    if circuit and not circuit.allow():
        if audit:
            audit({"ts": now(), "operation": f"retry_circuit_open_{op}", "result": "skipped",
                   "state": circuit._state})
        if fallback_fn:
            return fallback_fn()
        raise CircuitOpenError(f"熔断器打开({circuit._state})，拒绝执行 {op}")

    last_err = None
    for attempt in range(1, max_attempts + 1):
        try:
            result = fn()
            if circuit:
                circuit.on_success()
            if audit:
                audit({"ts": now(), "operation": f"retry_{op}", "attempt": attempt,
                       "result": "success"})
            return result
        except Exception as e:
            last_err = e
            if circuit:
                circuit.on_failure()
            if audit:
                audit({"ts": now(), "operation": f"retry_{op}", "attempt": attempt,
                       "error": str(e), "result": "failed"})
            if attempt < max_attempts:
                delay = base_delay * (2 ** (attempt - 1))
                if jitter:
                    delay *= random.uniform(0.8, 1.2)
                time.sleep(min(delay, 30))
    # 重试耗尽
    if audit:
        audit({"ts": now(), "operation": f"retry_{op}", "result": "exhausted"})
    if fallback_fn:
        try:
            r = fallback_fn()
            if audit:
                audit({"ts": now(), "operation": f"retry_fallback_{op}", "result": "success"})
            return r
        except Exception as fe:
            raise fe from last_err
    raise last_err

if __name__ == "__main__":
    # 自测：三种路径
    results = []
    cb = CircuitBreaker(threshold=2, cooldown=0)

    # 1. 首次失败、第二次成功
    calls = {"n": 0}
    def flaky():
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("transient")
        return "ok"
    results.append(("retry_then_success", with_retry(flaky, max_attempts=3, base_delay=0.05)))

    # 2. 重试耗尽 → fallback
    def always_fail():
        raise RuntimeError("permanent")
    results.append(("fallback", with_retry(always_fail, max_attempts=2, base_delay=0.05,
                                           fallback_fn=lambda: "degraded-mode")))

    # 3. 熔断打开 → CircuitOpenError
    # 用真实冷却期(10s)：触发熔断后在冷却窗口内 allow()=False，才能验证拒绝分支
    cb2 = CircuitBreaker(threshold=2, cooldown=10)
    for _ in range(3):
        try:
            with_retry(always_fail, max_attempts=1, base_delay=0.01, circuit=cb2)
        except Exception:
            pass
    try:
        with_retry(lambda: "x", circuit=cb2)
        results.append(("circuit", f"FAIL: 熔断未生效 (state={cb2._state})"))
    except CircuitOpenError:
        results.append(("circuit", "PASS: CircuitOpenError 正确抛出"))

    for name, val in results:
        print(f"{name}: {val}")