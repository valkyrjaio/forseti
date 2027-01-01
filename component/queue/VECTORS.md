# Queue test vectors

This document defines the inputs that the Queue vectors use in addition to [`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

---

## The application

The `queue.application.*` vectors use the inputs, the fixture and the test doubles that the Application component defines ([`VECTORS.md`](../application/VECTORS.md)).

---

## The job that a stage receives

The operation `queue.server.handler.job-handler.run` runs one job through every step of the server handler. Its cases check which job each stage after `JobReceived` receives, as [`LIFECYCLE.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/LIFECYCLE.md#what-each-stage-guarantees) defines it.

The job that arrives has the name `run`, an empty payload and no attribute. It is its first attempt of three. The application has debug mode off. Its config schedules one middleware of the test at each stage, and no other middleware. The route schedules none, because a case with no route still runs later stages. The object that settles the result does nothing.

`arrival` says what the middleware at `JobReceived` does:

| Value      | The middleware                   |
| ---------- | -------------------------------- |
| `passes`   | returns the job that it received |
| `replaces` | returns another job              |
| `answers`  | returns a result                 |
| `throws`   | throws a throwable               |

The other job has the same name and the attribute `x-replaced: yes`.

`route` says what the application has for the job:

| Value     | The application                                                                                                            |
| --------- | -------------------------------------------------------------------------------------------------------------------------- |
| `answers` | has the route for `run`. The route handler returns `ACK`.                                                                  |
| `throws`  | has the same route, and its handler throws a throwable. `RouteDispatched` does not run, because the handler gave no result |
| `missing` | has no route                                                                                                               |

The middleware of every later stage records the job that it receives, and passes its arguments on. The result names each stage that ran. The value is `replaced` for the other job, and `arrived` for the job that arrived. The test tells the two apart by the attribute, because a port can copy the job on its way. A stage that did not run is not in the result.
