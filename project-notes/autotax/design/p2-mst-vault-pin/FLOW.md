# Wireflow and permission matrix (design only)

```mermaid
flowchart TD
 A[AutoTax account A login on device 1 or 2] --> B{Existing legitimate recovery conditions satisfied?}
 B -->|No| C[Preserve ciphertext; approved fallback / enrollment]
 B -->|Yes| D[Sync encrypted owned MST; ordinary use stays PIN-free]
 D --> E[Danh sách MST: reveal locked]
 E --> F[Normal use / search / pagination / capacity]
 E --> G[Explicit Mở khoá kho mật khẩu]
 G --> H{PIN configured?}
 H -->|No| I[Optional enrollment with approved independent step-up]
 H -->|Yes| J[Verify PIN + current AAL2/device/session/epoch]
 I --> J
 J -->|Denied| K[Generic error / rate limit; remain locked]
 J -->|Approved| L[Short-lived own-reveal grant; zero password decrypt]
 L --> M[Click Hiện Pass on one owned row]
 M --> N{Server checks ownership and live grant}
 N -->|Denied or shared| K
 N -->|Approved| O[Decrypt exactly one row; readonly MST + MK]
 O --> P[Hide / switch row / close / expire / logout]
 P --> E
 G --> Q[Quên PIN]
 Q --> R[Verified email challenge + independent reauth]
 R --> S[Consume once; replace verifier, bump revision; revoke grants]
 S --> E
```

Separate shared-use path: member → active share authorization → approved constrained operation runner → authorized business result. **Never** member → decrypted leader password / leader DEK. Existing shared RPC violates this desired boundary; no implementation approval until safe alternate path.

| Actor / state | Own MST normal use (if entitled) | Own password reveal | Leader/shared MST use | Leader/shared password reveal | Own PIN reset |
|---|---|---|---|---|---|
| Owner A, recovered, reveal locked | Yes | No | Only authorized | No | Verified email + step-up |
| Owner A, valid reveal scope | Yes | Yes, one owned row | Only authorized | No | Revoke scopes, reset own |
| Same A on device 2, recovery pending | Existing safe policy only | No | Existing safe policy only | No | No release without approved proof |
| Member B, locked | Own entitlement | No | Authorized operation only | Never | Own account only |
| Member B, valid own scope | Own entitlement | Own rows only | Authorized operation only | Never | Own account only |
| Revoked member / stale session / wrong epoch | Deny affected use | No | No | Never | Approved recovery only |
| Admin / service role | No blanket user delegation | No blanket reveal | Only explicit authorized job | Never as generic API | No reset impersonation |
| Email token only | No new access | No | No | No | Cannot finish sensitive release/reset alone |
| Offline | Existing authorized offline behavior | Proposed no | Existing safe policy | Never | No |

Owner may also be member in another group. Key by credential owner+id, not MST string alone. Ownership vs entitlement separate. Same-account two-device recovery differs from cross-account sharing. No final PIN length, timeout, rate limit or relock parameter chosen.
