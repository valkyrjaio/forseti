# Auth test vectors

This document defines the test machinery that the Auth vectors use beyond
[`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

## Operation ids

Each port ships its own password hasher, so a hasher vector names the contract:
`auth.hasher.password-hasher.*`. The test runs the vector against the hasher of
the port.

## A user

A user input is a map. The test builds the component's own user class from it:

```json
{ "id": "u1", "username": "alice", "passwordHashOf": "secret", "resetToken": "token-1" }
```

- `id` and `username` set the identifier and the username. An absent key leaves
  the value unset.
- `passwordHashOf` sets the password value to the hash that the port's hasher
  makes of the given text. A vector never holds a hash, because a hash is random.
- `password` sets the password value to the given text, with no hash.
- `resetToken` sets the reset token.

A user result is a map of `id` and `username`. In a step result, a user gives
its username.

## A retrieval

A retrieval input is a map. `by` names the kind, and the other keys hold the
values:

| `by`              | Keys             |
| ----------------- | ---------------- |
| `id`              | `id`             |
| `username`        | `username`       |
| `id-and-username` | `id`, `username` |
| `reset-token`     | `resetToken`     |

```json
{ "by": "id-and-username", "id": "u1", "username": "alice" }
```

The retrieval fields are a map. The test replaces each field name with its
logical name: `id`, `username` or `resetToken`. The `Registry` names the field,
so no vector holds a field name.

## An attempt

An attempt input is a map of `retrieval` and, where the attempt takes one,
`password` and `code`. An absent key leaves the argument at its default:

```json
{ "retrieval": { "by": "username", "username": "alice" }, "password": "secret" }
```

## The authenticated set

A set input is a map of the state that the test gives the set:

```json
{ "currentId": "user-1", "impersonatedId": "user-2", "users": ["user-1", "user-2"] }
```

Each key is optional. The test starts with an empty set and adds each id in
`users`. It then sets the current id and the impersonated id. The `users` of
each case hold both ids. A port can use its own constructor to reach the same
state.

In `data.authenticated-users.is-user-authenticated`, `id` is the argument of
`isUserAuthenticated`, and every other key is a key of the set input. A case
with `steps` expects one result for each step instead of one bool.

The `all` field is a set. A test compares it without regard to order.

## The authenticator

An authenticator vector runs on a fixture that the test builds from the input:

- A session authenticator.
- An in-memory session, unless the input holds `session`.
- An in-memory store that holds the users in `users`.
- The port's own hasher.
- The component's own user class.
- `config.sessionItemId` names the session item. Without it, the authenticator
  uses its default.

```json
{
  "users": [{ "id": "u1", "username": "alice", "passwordHashOf": "secret" }],
  "config": { "sessionItemId": "orders.auth.users" },
  "steps": []
}
```

Each step runs on the authenticator. A step `authenticate` takes an attempt
input. A step `setAuthenticatedUsers` takes a set input.

A step `reload` is not an operation of the contract. It builds a new
authenticator over the same session, store, hasher and config. The later steps
and the projection use the new authenticator.

```json
{ "call": "reload" }
```

### The session of an authenticator

`session` in the input replaces the in-memory session with one that the case describes:

```json
{ "adapter": "cache-session", "id": "captured-id", "values": { "cart": "book" } }
```

- `adapter` names the session:

  | `adapter`         | Session                                                 |
  | ----------------- | ------------------------------------------------------- |
  | `cache-session`   | the cache session, over an in-memory cache              |
  | `cookie-session`  | the cookie session, on a request that carries no cookie |
  | `runtime-session` | the session that the runtime of the language owns       |

- `id` is the identifier that the test gives the session. Without it, the session
  starts with an identifier of its own.
- `values` holds the values that the test sets before the first step.
  Without `session`, `sessionValues` is an empty map.
- `headersSent` is true when the response headers count as sent from the first step on.
  The test sets the values before that. Without it, the headers are not sent.

`sessionIdChanged` compares the identifier before the first step with the one after
the last step. A test never compares a new identifier with a fixed value, because it
is random.

For `setStoredUnderNewId`, the test records the identifier of the session each time that
the authenticator writes the session item. It does so for every session, such as with a
subclass or a wrapper. The field is true when every recorded identifier differs from the one
before the first step. It is false when the session recorded none.

### The adapter scope

A file with the top-level key `adapter` applies only to a port that lists that adapter
for Auth in its manifest. The name is `runtime-session`, which stands for the adapter
that [`README.md`](https://github.com/valkyrjaio/architecture/blob/master/component/session/README.md)
of Session calls `<Runtime>Session`. Its operation id starts with `auth.runtime-session`.

### The projection

The projection reads the fields that `returns` lists, after the last step. The
test reads every field, also under `compare: subset`. Each case stores the user
that the current id and the impersonated id name after the last step, so every
field can be read. A case that fails does not need the stored users,
because the test reads no field after a failure.

## A store

A store vector for the in-memory store runs on an in-memory store that holds the
users in `users`. A store vector for the null store runs on a null store. Its
input holds `user`, a user input, for `create` and `update`, and `retrieval`, a
retrieval input, for `retrieve` and `hasRetrievable`. The test passes the user
to `update` with no change.

A step `create` takes a user input. A step `hasRetrievable` and a step
`retrieve` take a retrieval input. Each one reads the component's own user
class.

A step `update` takes a map of `user` and `changes`. The test builds the user as
it is stored, then sets each value in `changes` as a later change. `changes`
uses the user keys above.

```json
{
  "call": "update",
  "args": [{ "user": { "id": "u1", "username": "alice" }, "changes": { "resetToken": "token-1" } }]
}
```

A step `changeRetrieved` is not an operation of the contract. It sets each value
of its argument on the user that the last `retrieve` step returned, and it does
not call the store. The argument uses the user keys above.

```json
{ "call": "changeRetrieved", "args": [{ "resetToken": "token-1" }] }
```

## A class in a config

A class in a config value is an id: the kebab case of the class name, such as
`session-authenticator`, `orm-store`, `in-memory-store`, `null-store`, `user` and
`lockable-user`. A port maps each id to its own class.

## The hasher

`hash-password` takes the password. `confirm-password` takes a map of `password`
and `hashOf`. The test hashes `hashOf` with the port's hasher, then confirms
`password` against that hash:

```json
{ "password": "secret", "hashOf": "other" }
```

`hash-password` reads the hash through the fields in its `returns`. A test
compares the hash with the password, confirms the password against the hash, and
hashes the password a second time. The test never compares a hash with a fixed
value.
