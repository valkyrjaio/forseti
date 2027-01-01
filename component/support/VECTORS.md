# Support test vectors

This document defines the steps and the projection that the Support vectors use beyond
[`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

## Clock steps

A clock case is a sequence of the calls `get`, `getMilliseconds`, `freeze` and `unfreeze` on one
clock. The clock is the class that the operation names:

```json
{ "steps": [{ "call": "freeze", "args": [1760000000] }, { "call": "get" }, { "call": "unfreeze" }] }
```

- **An instant is a number in the unit of the clock:** whole seconds, or milliseconds. The test
  passes the number as it is, and converts nothing.
- **Only the `getMilliseconds` cases freeze a fraction.** For a clock that holds no fraction, the
  test cuts off the fraction before it calls `freeze`.
- **Each case starts with a clock that is not frozen, and ends with `unfreeze`.** The test also
  calls `unfreeze` when a case fails, so no case changes the next one.
- **The cases run in sequence.** The whole process can share a frozen instant, so no other test that
  reads or freezes the clock runs at the same time.

## A read of the host

The time of the host differs in each run, so no case states it. An `unfreeze` case projects
`readsHost` instead. The test runs the steps, and then it makes three reads in this order:

1. It reads the wall clock of the host, with no use of the component.
2. It calls `get` on the clock.
3. It reads the wall clock of the host again.

The test converts both host reads to the unit of the clock, and never the result of `get`. A clock
in a wrong unit then fails. The test cuts off the fraction of all three numbers, without rounding.
`readsHost` is `true` when the result of `get` is not before the first read and not after the second
read.
