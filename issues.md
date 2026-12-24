# Issues

- [ ] Retryable statuses are a fixed set. A service with a known retry policy for another status must change `catalog.py`.
- [ ] The checker does not compare the catalog with the statuses or codes that the API really returns.
- [ ] Only the first problem of a missing or mistyped field is reported; the file must be fixed and checked again for the rest.
