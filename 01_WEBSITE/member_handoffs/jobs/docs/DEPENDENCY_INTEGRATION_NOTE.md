# Dependency Integration Note

Validated component environment: Python 3.12.4.

| Dependency | Validated component | Shared platform |
|---|---|---|
| joblib | 1.4.2 | 1.6.0 |
| threadpoolctl | 2.2.0 | 3.8.0 |

The validated component environment and original dependency pins remain unchanged. Confirm the final shared versions with the integration lead. If the shared platform versions are selected, verify component compatibility and unchanged ranking outputs in an isolated environment before integration acceptance.

No dependency update, algorithm modification or research rerun was performed during handoff preparation. See validation/ENVIRONMENT_VALIDATION.txt and the original dependency lock files.

## Shared Environment Validation Results

The complete set of 17 platform dependency pins was installed in an independent Python 3.12.4 environment. Pip check passed. All 11 recorded synthetic compatibility cases passed with exact output equality, zero differences and exit code 0. Runtime: 553.493 seconds. Original archives and all 234 extracted source files remained unchanged.

This verifies local component compatibility with joblib 1.6.0 and threadpoolctl 3.8.0. The original validated environment remains preserved. See validation/SHARED_ENV_COMPATIBILITY_SUMMARY.json and the separate shared compatibility replay script. On Windows, use a short private output root such as D:/NEXORA_SHARED_RUNS to avoid long-path extraction errors. Full shared application and external PDF acceptance remain integration tasks.
