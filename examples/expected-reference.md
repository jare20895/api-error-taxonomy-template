# API error codes

| Code | HTTP | Retry | Title | Description |
| --- | ---: | --- | --- | --- |
| `INTERNAL_ERROR` | 500 | no | Internal error | An unexpected error occurred. The request ID is in the response for support. |
| `NOT_FOUND` | 404 | no | Not found | The resource does not exist or is not visible to the caller. |
| `RATE_LIMITED` | 429 | yes | Too many requests | The caller exceeded the rate limit. Wait for the Retry-After period. |
| `UPSTREAM_UNAVAILABLE` | 503 | yes | Dependency unavailable | A dependency is not responding. The request can be retried with backoff. |
| `VALIDATION_FAILED` | 422 | no | Validation failed | One or more fields did not pass validation. The response lists the fields. |
