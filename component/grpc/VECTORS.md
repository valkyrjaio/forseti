# Grpc test vectors

This document defines the inputs that the Grpc vectors use in addition to [`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

---

## The application

The `grpc.application.*` vectors use the inputs, the fixture and the test doubles that the Application component defines ([`VECTORS.md`](../application/VECTORS.md)).

---

## The call that a stage receives

The operation `grpc.server.handler.service-handler.run` runs one call through every step of the server handler. Its cases check which call each stage after `CallReceived` receives, as [`LIFECYCLE.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/LIFECYCLE.md#what-each-stage-guarantees) defines it.

The call that arrives is a buffered call of `/test.Service/Run`. It holds no message, no metadata and no deadline. The application has debug mode off. Its config schedules one middleware of the test at each stage, and no other middleware. The route schedules none, because a case with no route still runs later stages. The outbound stream accepts every write and keeps nothing.

`arrival` says what the middleware at `CallReceived` does:

| Value      | The middleware                    |
| ---------- | --------------------------------- |
| `passes`   | returns the call that it received |
| `replaces` | returns another call              |
| `answers`  | returns a response                |
| `throws`   | throws a throwable                |

The other call has the same method and the metadata `x-replaced: yes`.

`route` says what the application has for the call:

| Value     | The application                                                                                                              |
| --------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `answers` | has the route for `/test.Service/Run`. The route handler returns a successful response with no message.                      |
| `throws`  | has the same route, and its handler throws a throwable. `RouteDispatched` does not run, because the handler gave no response |
| `missing` | has no route                                                                                                                 |

The middleware of every later stage records the call that it receives, and passes its arguments on. The result names each stage that ran. The value is `replaced` for the other call, and `arrived` for the call that arrived. The test tells the two apart by the metadata, because a port can copy the call on its way. A stage that did not run is not in the result.
