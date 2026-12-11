# 0033: Finite Cocos interval clock

English | [简体中文](0033-cocos-interval-clock.zh-CN.md)

Status: implemented; native comparison scoped to Cocos2d-x 3.17.2 and Godot 4.6.3.

## Contract

The optional [CocosIntervalClock](../src/anything_to_godot/runtime/cocos_interval_clock.gd) is an explicitly stepped RefCounted helper. It produces normalized progress and completion state for one finite interval. Callers supply the scheduler delta and own interpolation, event dispatch, pause, cancellation and callback ordering. It is not an ActionManager, Sequence or general action translator.

- `start(seconds)` accepts finite, nonnegative durations representable as float32. Zero uses the source epsilon. Success resets elapsed/first-step state; invalid input returns false without changing the current interval.
- `advance(delta)` accepts finite, nonnegative float32-representable deltas without accumulator overflow. It initializes the first step at epsilon, then accumulates subsequent deltas as float32. It returns clamped float32 progress.
- Before configuration or for invalid deltas, `advance` returns NaN and leaves state unchanged.
- `is_finished()` reports whether a configured interval has reached its duration. Callers dispatch completion once and decide when to stop advancing.

Copy the helper and its [notice](../src/anything_to_godot/runtime/COCOS_ACTION_NOTICE.txt) into the target. The wheel includes both. The mapping and source references are under [ActionInterval.step](../docs/migration/cocos2dx.md#actioninterval).

## Acceptance

The maintained [C++ fixture](../tests/engine/cocos_interval_reference.cpp) calls native MoveTo without displaying a window. Compile it as the entry point of an independently supplied Windows Cocos2d-x 3.17.2 host; run it from an external working directory to write interval-reference.json. Header and runtime version checks reject another source version. Source SDK setup and compilation remain caller-owned.

The fixture covers four durations, including zero, with six supplied deltas each. Compare its 24 elapsed/progress/completion records:

```sh
python -B tests/check_cocos_interval.py \
  --reference /work/native/interval-reference.json \
  --godot /tools/godot \
  --workspace /work/interval-check
```

The check also exercises invalid inputs and restart, and requires an intentionally incorrect first-step implementation to fail. Latest reports/logs stay beside the automatically cleaned work directory. Native vectors and this negative control passed on the stated versions. They do not establish scheduler order, speed scaling, repeated/reversed/eased actions, callback reentrancy or whole-game equivalence.
