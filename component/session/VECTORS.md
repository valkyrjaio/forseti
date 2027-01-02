# Session test vectors

This document defines the inputs and the projections that the Session vectors use in addition to [`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

---

## The cookie of a session

The operations of `session.manager.cookie.cookie-session` test that a cookie adapter adds its cookie to the response cookie collection, as [`SESSION.md`](https://github.com/valkyrjaio/architecture/blob/master/projects/valkyrja/session/SESSION.md#the-cookie-of-a-cookie-adapter) defines it. They have the adapter `cookie`. The name leaves out the role, as `pusher` does for `PusherBroadcaster`. The Auth vectors name the same class `cookie-session`, because an Auth adapter names the session that Auth uses. A port that ships `CookieSession` lists it in its manifest:

```json
{ "adapters": { "session": ["cookie"] } }
```

Each case has a container of its own and a request that carries no cookie. The test builds the session with them, starts it when the constructor does not, and then runs `steps` on the session.

| Key          | Is                                                                                                                                                                                                                                                                                                 |
| ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`         | the id of the session, which is also the name of its cookie                                                                                                                                                                                                                                        |
| `collection` | when the test puts a new collection on the container. An absent key puts it there before the test builds the session. `late` puts it there after that, and before the first step. `replaced` is as an absent key, and the test also puts a second new collection in its place before the last step |
| `steps`      | the calls on the session, in order                                                                                                                                                                                                                                                                 |

`cookies` in the result holds each cookie that `getAll` returns for the collection that the container holds at the end. `name` is the name of the cookie. `values` is what `all` returns for a second session with the same id, on a request that carries the cookie. The test starts that session the same way. The value of the cookie itself is a text that each port writes in its own form, so the test does not compare it.

```json
{
  "id": "session",
  "collection": "late",
  "steps": [{ "call": "set", "args": ["user", "1"] }]
}
```
