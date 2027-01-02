# Http test vectors

This document defines the inputs that the Http vectors use in addition to [`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

---

## The server variables

Five operations read a request from server variables. The server variables are a plain map from the name of a variable to its text, such as `REQUEST_URI`. The marshal of every port takes this map, whatever the server of the port gives. The test passes the map as it is, and it needs no server.

| Operation                                                                         | Input                  |
| --------------------------------------------------------------------------------- | ---------------------- |
| `http.message.header.factory.header-factory.marshal-headers`                      | the map itself         |
| `http.message.uri.factory.marshal-uri-factory.marshal-request-uri`                | the map itself         |
| `http.message.request.factory.request-factory.from-globals`                       | `server`               |
| `http.message.uri.factory.marshal-uri-factory.marshal-host-and-port-from-headers` | `server` and `headers` |
| `http.message.uri.factory.marshal-uri-factory.marshal-uri-from-server`            | `server` and `headers` |

`server` holds the map. `headers` is a map from the name of a header to its value.

```json
{
  "server": { "SERVER_NAME": "example.com", "REQUEST_URI": "/path" },
  "headers": { "X-Forwarded-Proto": "https" }
}
```

The same map gives the same request in every port. The raw request below covers the other end: it starts from the request of the port's own server.

---

## A raw request

The operation `http.message.request.factory.request-factory.from-raw-request` gives a request as a client sends it. The operation stands for the factory method that reads the request of the port's own server, because each port names that method after its server. It is never the method that makes a JSON request. The test builds the input of that method from the raw request, and it reads the server request that comes back.

| Key        | Is                                                              |
| ---------- | --------------------------------------------------------------- |
| `method`   | the method of the request line                                  |
| `target`   | the request target of the request line                          |
| `protocol` | the HTTP version of the request, such as `HTTP/1.1` or `HTTP/2` |
| `secure`   | `true` when the connection uses TLS                             |
| `headers`  | a list of a name and a value for each header, in order          |

```json
{
  "method": "GET",
  "target": "/users/42?page=2",
  "protocol": "HTTP/1.1",
  "secure": false,
  "headers": [["Host", "example.com"]]
}
```

The result gives `protocol` as the version alone, so `HTTP/1.1` gives `1.1`, and `HTTP/2.0` gives `2`.

A port whose factory reads server variables sets these, and no other:

| Variable                           | From                                                    |
| ---------------------------------- | ------------------------------------------------------- |
| `REQUEST_METHOD`                   | `method`                                                |
| `REQUEST_URI`                      | `target`                                                |
| `QUERY_STRING`                     | the part of `target` after the first `?`, or empty text |
| `SERVER_PROTOCOL`                  | `protocol`                                              |
| `HTTPS`                            | `on` when `secure` is `true`. It is absent otherwise    |
| `CONTENT_TYPE` or `CONTENT_LENGTH` | the header of that name                                 |
| `HTTP_` and the name of the header | each other header, in upper case, with `_` for each `-` |

---

## A stream mode

`input.mode` in a stream vector is one of the case names in this table. The mode sets
what a caller can do, and what opening the stream does:

| Case                | Text | Read | Write | On open                                                           |
| ------------------- | ---- | ---- | ----- | ----------------------------------------------------------------- |
| `READ`              | `r`  | yes  | no    | starts at the beginning, and fails if the resource is missing     |
| `READ_WRITE`        | `r+` | yes  | yes   | starts at the beginning, and fails if the resource is missing     |
| `WRITE`             | `w`  | no   | yes   | removes the content, and creates the resource if it is missing    |
| `WRITE_READ`        | `w+` | yes  | yes   | the same as `WRITE`                                               |
| `WRITE_END`         | `a`  | no   | yes   | creates the resource if it is missing. Each write goes to the end |
| `WRITE_READ_END`    | `a+` | yes  | yes   | the same as `WRITE_END`                                           |
| `CREATE_WRITE`      | `x`  | no   | yes   | creates the resource, and fails if it exists                      |
| `CREATE_WRITE_READ` | `x+` | yes  | yes   | the same as `CREATE_WRITE`                                        |
| `WRITE_CREATE`      | `c`  | no   | yes   | keeps the content, and creates the resource if it is missing      |
| `WRITE_READ_CREATE` | `c+` | yes  | yes   | the same as `WRITE_CREATE`                                        |

The operations `is-mode-readable` and `is-mode-writeable` of the stream factory take the mode as text. The text is the one in the table, and it can also hold a flag that changes neither answer, such as the `b` in `rb`. A text with no mode in it is not readable and not writeable. A `+` on its own is both.

An absent `mode` leaves the stream at the default mode of the port. That mode reads and writes, and it writes at the position of the stream, not at the end. The vectors test the read column, the write column and the writes that go to the end. They do not test what opening does, because a port can hold a stream in memory.

```json
{ "mode": "READ", "steps": [{ "call": "isReadable" }] }
```

---

## The position of a stream

`position` is the position of the stream that the object holds, before the
operation. Build the object, move its stream there with `seek`, and then run the
operation. An absent key leaves the stream at its start.

---

## Bytes

A map whose only key is `hex` is bytes, as an argument, as a result and as the content of a stream. The value holds two lowercase hexadecimal characters for each byte, and empty text is no bytes. Plain text stays text.

```json
{ "steps": [{ "call": "writeBytes", "args": [{ "hex": "8950ff000a" }] }] }
```

`writeBytes` and `getBytes` are the byte methods of the stream. A port whose `read`, `getContents` and `write` keep every byte has neither method, so its test calls `write` and `getContents` for them, and it compares the result as bytes. Where these three methods take and return bytes, the test passes a text as its UTF-8 bytes, and reads returned bytes as UTF-8 when the case expects a text.

---

## The application

The `http.application.*` vectors use the inputs, the fixture and the test doubles that the Application component defines ([`VECTORS.md`](../application/VECTORS.md)).

---

## A request struct

The vectors of a request struct and of the request struct middleware name their struct in `struct`, as a fixture. `null` stands for a route with no request struct. The fixture holds these keys:

| Key          | Is                                                                                                                                                           |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `fields`     | the name of each field, in order                                                                                                                             |
| `listFields` | the names that `getListFields` returns. Without this key, the struct does not override the method                                                            |
| `rules`      | a map from a field to its validation rules. Each one is the class name of a rule in kebab case, such as `not-empty` for `NotEmpty`. An absent key is no rule |

```json
{ "fields": ["term", "tags[]"], "listFields": ["tags[]"] }
```

---

## A route

A route with the key `parameters` or `regex` is a dynamic route, also when the list is empty or the text is empty. A route with neither key is a static route. The test processes each route before it adds the route to the collection.

---

## The redirect of a trailing slash

The input of `http.server.middleware.request-received.redirect-trailing-slash-middleware.request-received` holds the parts of the uri of the request. Each key names an argument of the `Uri` constructor, and the test passes every key that the case gives. An absent key leaves the argument at its default.

---

## The response cache

The two operations of `http.server.middleware.cache-response-middleware` test the two halves of the response cache. [`HTTP.md`](https://github.com/valkyrjaio/architecture/blob/master/projects/valkyrja/http/HTTP.md) defines its rules, and the Http [`README.md`](https://github.com/valkyrjaio/architecture/blob/master/projects/valkyrja/http/README.md#cache-a-whole-response) adds the rules for debug mode and for an entry that exists already. `request-received` is the read half, and `response-sent` is the write half. Each case starts with an empty cache and uses the middleware with no override. Only the middleware that stores `cached` has one.

A request has these keys. Each key except `method` can be absent, and the request then has the default of the port:

| Key                                       | Is                                                                     |
| ----------------------------------------- | ---------------------------------------------------------------------- |
| `method`                                  | the method                                                             |
| `scheme`, `host`, `port`, `path`, `query` | the argument of the `Uri` constructor with that name                   |
| `headers`                                 | a map from the name of a header to its value                           |
| `cookies`                                 | the cookie parameters, as a map from the name of a cookie to its value |
| `attributes`                              | the attributes, as a map from the name of an attribute to its value    |

`cached` is an entry that the cache holds, or `null` for no entry:

| Key                         | Is                                                                                                           |
| --------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `request`                   | the request that the entry belongs to                                                                        |
| `status`, `headers`, `body` | the stored response. An absent key gives a response with no such header, or with an empty body               |
| `text`                      | the whole content of the entry, in place of a response. The test stores a 200 response and replaces the file |
| `age`                       | how many seconds ago the cache stored the entry. An absent key gives an entry that the cache stored just now |

The test stores the entry with both halves of a middleware whose `isCacheableResponse` accepts every response. An entry can therefore hold a response that the default rules refuse.

For `age`, the test moves the time of the stored entry back by that many seconds, and leaves the clock alone. The clock can go on while a test runs, so the `Age` header can be some seconds larger than `age`. The result therefore gives `age` and `entryAge` rounded down to a whole minute: 60 to 119 seconds give 60. `entryAge` shows that a replay does not renew the entry.

`debug` is `true` when the middleware of the case runs in debug mode.

A `body` is a text, or bytes as the section [Bytes](#bytes) defines them. No case gives a header value as bytes, because the text of some languages holds characters and not bytes. A port whose text holds any byte tests such a header in its own suite.

The input of `response-sent` also has these keys:

| Key                         | Is                                                                                                                   |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `request`                   | the request that the read half receives. The write half receives the request that the read half passes on            |
| `readHalf`                  | `false` when the read half does not run. The write half then receives `request` itself                               |
| `changes`                   | the keys of the request that a middleware between the two halves replaces                                            |
| `cached`                    | an entry that another request stores after the read half ran and before the write half runs                          |
| `status`, `headers`, `body` | the response that the write half receives. An absent key gives a response with no such header, or with an empty body |

```json
{
  "request": { "method": "GET", "host": "example.com", "path": "/a" },
  "changes": { "host": "shop.example.com" },
  "status": 200
}
```

---

## The request that a stage receives

The operation `http.server.handler.request-handler.run` runs one request through every step of the server handler. Its cases check which request each stage after `RequestReceived` receives, as [`LIFECYCLE.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/LIFECYCLE.md#what-each-stage-guarantees) defines it.

The request that arrives is a `GET` of `/`. The application has debug mode off. Its config schedules one middleware of the test at each stage, and no other middleware. The route schedules none, because a case with no route still runs later stages. The object that sends the response does nothing.

`arrival` says what the middleware at `RequestReceived` does:

| Value      | The middleware                       |
| ---------- | ------------------------------------ |
| `passes`   | returns the request that it received |
| `replaces` | returns another request              |
| `answers`  | returns a response                   |
| `throws`   | throws a throwable                   |

The other request has the same method and path, and one header more, `x-replaced: yes`.

`route` says what the application has for the request:

| Value     | The application                                                                                                              |
| --------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `answers` | has the route for `GET /`. The route handler returns an empty response.                                                      |
| `throws`  | has the same route, and its handler throws a throwable. `RouteDispatched` does not run, because the handler gave no response |
| `missing` | has no route                                                                                                                 |

The middleware of every later stage records the request that it receives, and passes its arguments on. The result names each stage that ran. The value is `replaced` for the other request, and `arrived` for the request that arrived. The test tells the two apart by the header, because a port can copy the request on its way. A stage that did not run is not in the result.

---

## The collected cookies

Three operations test the response cookie collection, as [`HTTP.md`](https://github.com/valkyrjaio/architecture/blob/master/projects/valkyrja/http/HTTP.md#the-response-cookie-collection) defines it. A cookie in an input is a map of the arguments of the `Cookie` constructor. An absent key leaves the argument at its default.

`http.server.collection.response-cookie-collection.add` adds `cookies` to a new collection, in order.

`http.server.handler.request-handler.send` and `http.server.handler.request-handler.terminate` test a step of the server handler with a whole request. The test of `send` calls `handle`, and passes the response to `send`. The test of `terminate` calls `run`, because `run` decides which response `terminate` receives.

The request is a `GET` of `/` with no cookie, and it has a child container of its own. Debug mode is off. The config schedules one middleware of the test at each stage, and the route schedules none. The route handler returns a 200 response with the body `page`.

Each key of the input can be absent:

| Key        | Is                                                                                                                                                                             | Absent             |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------ |
| `add`      | a map from a place to the cookies that the code there adds to the collection, in order. A place is a stage, or `handler` for the route handler                                 | no cookie          |
| `response` | the cookies that the route handler sets on its response with `withCookie`                                                                                                      | no cookie          |
| `arrival`  | what the middleware at `RequestReceived` does after it added its cookies, as in [The request that a stage receives](#the-request-that-a-stage-receives)                        | `passes`           |
| `route`    | what the application has for the request, as in the same section. The route handler adds its cookies before it throws                                                          | `answers`          |
| `sending`  | what the middleware at `SendingResponse` does after it added its cookies: `passes`, `throws`, or `replaces` for a new 200 response with the body `replaced` and with no cookie | `passes`           |
| `sender`   | what the object that sends the response does: `sends`, or `throws`                                                                                                             | `sends`            |
| `before`   | the cookies of a collection that the child container holds before the call                                                                                                     | no collection      |
| `earlier`  | the cookies that the route handler adds in an earlier request. The test calls `run` for that request, with another child of the same parent container                          | no earlier request |
| `handle`   | `false` when the test calls `send` and not `handle`. The test then passes a response with the cookies of `response`                                                            | `true`             |

The config for `terminate` also schedules `CacheResponseMiddleware`, with no override, at `RequestReceived` after the middleware of the test, and at `ResponseSent`. The cache starts empty. When `cached` is `true`, it holds a 200 response for the same request instead, with the body `entry` and with no cookie. The test stores that entry as the section [The response cache](#the-response-cache) says.

The response that the middleware at `RequestReceived` returns for `answers` has no cookie. The middleware at `SendingResponse` reads `getAll` before it adds its cookies.

```json
{
  "sending": "throws",
  "response": [{ "name": "r", "value": "1" }],
  "add": { "handler": [{ "name": "a", "value": "1" }] }
}
```
