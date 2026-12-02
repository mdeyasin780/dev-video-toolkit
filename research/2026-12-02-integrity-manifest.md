# 2026-12-02 research: media integrity manifests

GitHub's artifact-attestation guidance emphasizes provenance and integrity claims for artifacts and manifests containing hashes. It also distinguishes attestation from a guarantee that content is secure; verification and policy still matter.

Python's standard-library `hashlib` provides SHA-256 and incremental file hashing. The new utility uses chunked SHA-256 reads so a large video is not loaded into memory. It creates a local integrity manifest only; it does not upload files, sign attestations, or claim that a hash proves the media is safe.

This is useful after copying footage between storage locations: a later run can compare the recorded digest and size to detect accidental corruption or replacement that metadata-only comparison may miss.

Sources:

- https://docs.github.com/en/actions/concepts/security/artifact-attestations
- https://docs.python.org/3/library/hashlib.html
