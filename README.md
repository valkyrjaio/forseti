<p align="center"><a href="https://valkyrja.io" target="_blank">
    <img src="https://raw.githubusercontent.com/valkyrjaio/art/refs/heads/26.x/long-banner/orange/default.png" width="100%">
</a></p>

# Valkyrja Forseti

The home of the test vectors that every [Valkyrja][valkyrja url] language port
runs. A test vector states one behavior of a component as data: an input, and
the result that every port must produce.

This repository holds the vectors and what explains them. The
[architecture repository][architecture url] holds the rules, the behavior and
the reasons. Its [`TEST_VECTORS.md`][test vectors url] defines a vector.

This repository states what must be. A port that gives another result is the
defect, and the port gets the fix.

[valkyrja url]: https://valkyrja.io
[architecture url]: https://github.com/valkyrjaio/architecture
[test vectors url]: https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md
