# Session test vectors

This document defines the inputs and the projections that the Session vectors use in addition to [`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

---

## The cookie of a session

The operations of `session.manager.cookie.cookie-session` test that a cookie adapter adds its cookie to the response cookie collection, as [`SESSION.md`](https://github.com/valkyrjaio/architecture/blob/master/component/session/SESSION.md#the-cookie-of-a-cookie-adapter) defines it. They have the adapter `cookie`.

Each case has a container of its own and a request that carries no cookie. The test builds the session with them, and then runs `steps` on the session.

| Key          | Is                                                                                                                                                                   |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`         | the id of the session, which is also the name of its cookie                                                                                                          |
| `collection` | `late` when the test puts the new collection on the container after it built the session. An absent key puts the collection there before the test builds the session |
| `steps`      | the calls on the session, in order                                                                                                                                   |

`cookies` in the result holds each cookie that `getAll` of the collection returns. `name` is the name of the cookie. `values` is what `all` returns for a second session with the same id, on a request that carries the cookie. The value of the cookie itself is a text that each port writes in its own form, so the test does not compare it.

```json
{
  "id": "session",
  "collection": "late",
  "steps": [{ "call": "set", "args": ["user", "1"] }]
}
```
