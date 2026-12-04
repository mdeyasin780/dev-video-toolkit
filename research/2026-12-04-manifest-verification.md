# 2026-12-04 research: manifest verification

The previous contribution created SHA-256 media manifests. Today's follow-up addresses the practical handoff step: verifying a destination folder against that manifest after copying footage.

Python's official `hashlib` documentation describes SHA-256 and incremental file digest computation. GitHub's artifact-attestation guidance explains that hashes and attestations support provenance and integrity checks, but verification still requires an explicit policy and does not prove that an artifact is safe. The new verifier follows that boundary: it reports match, mismatch, missing, unreadable, and invalid-manifest states without claiming security beyond byte equality.

Sources:

- https://docs.python.org/3/library/hashlib.html
- https://docs.github.com/en/actions/concepts/security/artifact-attestations
