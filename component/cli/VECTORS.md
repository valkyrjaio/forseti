# Cli test vectors

This document defines the inputs that the Cli vectors use in addition to [`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

---

## The application

The `cli.application.*` vectors use the inputs, the fixture and the test doubles that the Application component defines ([`VECTORS.md`](../application/VECTORS.md)).

---

## The input that a stage receives

The operation `cli.server.handler.input-handler.run` runs one input through every step of the server handler. Its cases check which input each stage after `InputReceived` receives, as [`LIFECYCLE.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/LIFECYCLE.md#what-each-stage-guarantees) defines it.

The input that arrives names the command `run`, has the caller `arrived`, and holds no argument and no option. The application has debug mode off. Its config schedules one middleware of the test at each stage, and no other middleware. The route schedules none, because a case with no route still runs later stages. The object that writes the output does nothing, and the process does not end.

`arrival` says what the middleware at `InputReceived` does:

| Value      | The middleware                     |
| ---------- | ---------------------------------- |
| `passes`   | returns the input that it received |
| `replaces` | returns another input              |
| `answers`  | returns an output                  |
| `throws`   | throws a throwable                 |

The other input names the same command and has the caller `replaced`.

`route` says what the application has for the input:

| Value     | The application                                                                                                            |
| --------- | -------------------------------------------------------------------------------------------------------------------------- |
| `answers` | has the command `run`. The route handler returns an output with no message and the exit code of a success.                 |
| `throws`  | has the same route, and its handler throws a throwable. `RouteDispatched` does not run, because the handler gave no output |
| `missing` | has no route                                                                                                               |

The middleware of every later stage records the input that it receives, and passes its arguments on. The result names each stage that ran. The value is `replaced` for the other input, and `arrived` for the input that arrived. The test tells the two apart by the caller, because a port can copy the input on its way. A stage that did not run is not in the result.
