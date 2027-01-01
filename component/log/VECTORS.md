# Log test vectors

This document defines the input and the projections that the Log vectors use beyond
[`TEST_VECTORS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md).

## The loggers

The key `adapter` of a case names the logger:

- **`file`** is the logger that writes each record to a file. Where the standard logging interface
  already writes files, the test runs the cases on that logger, with the format that the provider of
  the port gives it. The test builds the logger with the lowest severity that the case gives in
  `lowestSeverity`, or with `DEBUG` when the key is absent.
- **`in-memory`** is the logger that keeps the records in a list. It takes the input of a `file` case
  without `file`.
- **`null`** is the null logger. A case for it has no file and no time, because the logger has no
  output to read. The case checks that the call succeeds. Where the case holds `throws`, it checks
  the exception instead.

## The input of a file case

- **`file`** is a fixture. The test copies the fixture to a temporary directory, and the logger
  writes to the copy. When the key is absent, the logger writes to a file that does not exist yet.
- **`time`** is the time of the record. The test freezes the millisecond clock of Support at this time.
- **`timezone`** is the default time zone. The test sets it before it builds the logger and restores the earlier
  one after it. It is `UTC` when the key is absent.
- **`message`** and **`context`** are the arguments of the call. When `context` is absent, the test
  calls the operation without it.
- **A context holds only values that the JSON writer of every language spells alike**, and its names
  are in alphabetical order, so a language whose map keeps no order writes the same text.
- **`severity`** is the name of a severity in upper case, and only the `log` operation takes it.
  `TRACE` is not a severity. Where the type holds only the eight severities, the test passes no value
  instead, which is outside the set too.
- **`throwable`** has a `type` and a `message`. The type `first` is a concrete throwable class in the
  fixtures of the port. A function in the fixtures creates the throwable, and it raises and catches
  the throwable in a language that records a trace only then.

## The projection of a record

`content` is the text of the file after the call, read as UTF-8. The test replaces each line ending
of the host with `\n`, and it changes nothing else. `content` is an empty text when the logger writes
nothing, also when no file exists. `content` is `null` for the null logger.
For the in-memory logger, `content` is the text of each record in its list, joined in their order. Each text holds
its line ending, and the test replaces it in the same way.

## The projection of a throwable

`content` is the same text with three replacements, because their contents differ in each language:

- The code that `ThrowableFactory` gives for the throwable, after `Trace Code: `, becomes `{traceCode}`.
- The type of the throwable, after `Type: `, becomes `{type}`.
- The lines between the two fences become the one line `{trace}`, when they hold the first frame of
  the trace as the port writes it.

The test replaces only a text that is right, so a wrong one stays and the case fails.
