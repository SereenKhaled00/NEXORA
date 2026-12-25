# Salma integration handoff — updated standalone component

**Scope:** verified standalone Skills, Learning and Course Traceability
component. The shared parser/ranker/session adapter, team layout and end-to-end
integration remain pending. No changes to the research algorithms or approved
research results are made by this packaging update.

## Local modes

- mock: illustrative synthetic preview.
- demo: supplied single-candidate research example.
- operational: approved v1.2 snapshot, fixed authorized resume ID selected at
  startup. Reads the nine pinned CSVs in Runtime_Data/Operational_v1_2; no
  reranking or course regeneration. This is a local research preview, not
  a login/session implementation.
- external: consumes a supplied candidate and already computed direct Top-5
  recommendations, using approved job profiles. No ranking or CV extraction.

Use the local README for commands. The preparation script for the nine frozen
CSV files is included for reproducibility; it needs the original approved
upstream archives in their existing sibling directories and refuses overwrite.
The supplied staged CSVs suffice for the operational preview.

## Import and register

Add Source_Code to the application's import path, or deliberately migrate
resource paths and rerun tests. Keep salma_services, salma_web and
FINAL_MEMBER_PACKAGE as siblings until that migration.

```python
from salma_web.skills import create_skills_blueprint
from salma_web.learning import create_learning_blueprint
from salma_web.runtime_modes import external_gap

# Illustrative ONLY. Implement these using the approved shared contract.
def provider():
    payload = current_candidate_payload()  # authorized, request/session scoped
    profiles = approved_job_profiles_for(payload)
    return external_gap(payload, profiles)

app.register_blueprint(create_skills_blueprint(provider, mode='external'))
app.register_blueprint(create_learning_blueprint(provider, mode='external'))
```

Register /skills, /learning, /learning/traceability and /salma-assets once.
Endpoints: salma_skills.skills_page, salma_learning.learning_page,
salma_learning.traceability_page. Replace/extend the provisional base layout
using the shared layout. Preserve template context, route links and asset
namespace. Do not use a fixed-candidate preview lambda for multi-user traffic
or cache candidate output globally. Immutable shared reference resources may
be cached. If mode changes per request, the shared integration must explicitly
support it; the current blueprint mode is bound at registration.

## Standalone external contract (unchanged implementation)

external_gap(payload, job_profiles) takes nonempty string resume_id,
accepted_uris (vetted URI list or null) OR raw_skills (list or null), optional
restricted candidate-specific disputed_uris, and recommendations (0–5 direct
rows with unique job_id/rank 1–5, original ordering and scores). Job profiles
are keyed by job ID: {uris: [...], status: 'accepted'|'unknown'}. Unknown job
profiles require no accepted URI evidence; absent job profile is unknown.
Disputed and accepted sets must not overlap. Do not pass Career Opportunities.
The standalone accepted empty list represents known empty evidence; null is
unknown. Raw skills without accepted mappings produce unknown.

## Shared contract reconciliation (pending Sereen's adapter)

The parser provides accepted_esco_uris (not accepted_uris), extraction_status,
skills_status and data_snapshot, with profile revision and readiness metadata.
The platform must adapt names and types without rerunning normalization on
accepted URIs or interpreting an unsuccessful/no-accepted extraction as proof
that the candidate lacks all required skills. Treat no_accepted_esco and
none_extracted as separate upstream cases and unknown skill evidence unless
the final approved evidence policy explicitly establishes otherwise. Do not
invent a partial skills_status or candidate disputes when a Verification
Register is absent. Preserve extraction_status and snapshot provenance; do not
assume the external source snapshot is the string v1.2. Respect the platform's
final readiness and authorization policy and current profile revision.
The shared adapter is not implemented or certified by this packaging update.

Keep Layan's direct-job IDs, ranks and scores unchanged; no duplicate ranking
or recommendation engine is introduced. Separate unknown evidence from true
zero coverage. Reject cross-candidate/session data and stale revisions.
The standalone external interface above is not the final team contract.

## Output and evidence policy

analyze_top5 / external_gap yield recommendations, pair_summaries,
skill_details (and normalization for external). Pair keys include resume_id,
job_id, rank; coverage is null when unknown. Evidence records include
conceptUri, esco_preferred_label, skill_evidence_status and
eligible_for_course_priority. recommend_learning yields priorities, courses,
skill_explanations, skill_coverage, course_to_job_traceability,
uncovered_skills and evidence_status. Only Not Evidenced is actionable.
Preserve approved course mapping and research limits (five prioritized
mapped skills, three candidates per skill, ten courses per candidate).
Exact per-skill approved mapping details are shown; mapping approval is not a
guarantee of competency or course effectiveness. Job/course filters change
presentation scope only. Original ranks, scores and links remain unchanged.

## Acceptance checks before shared integration is approved

1. Confirm reference snapshots, exact dependency versions and shared adapter.
2. Test PDF / title Option B -> candidate -> direct Top-5 -> skill evidence ->
   recommendations and traceability, preserving ranking and evidence.
3. Test no accepted ESCO, no extracted skills, unknown vs zero, disputes,
   absent job profiles, no recommendations, no approved courses, invalid
   IDs, profile changes and candidate/session isolation.
4. Verify shared navigation/layout, mobile behaviour, error states and safe links.
5. Run local regression plus shared end-to-end integration tests. Record actual
   results, never infer shared integration success from the standalone tests.

## Hand-off inventory and confidentiality

The stable staged manifest enumerates the reviewed source, tests, reference
data and documentation. New test evidence is bound to that manifest and
verified in the builder. FINAL_FILE_SHA256.json covers all archive payloads
except itself. The archive contains candidate-linked operational results and
the verified job-profile CSV: authorized team use only. Exclude runtime
candidate data, job profiles, .venv, caches, backups and nested archives from
public Git/GitHub. Agree the private data delivery policy with Sereen.
