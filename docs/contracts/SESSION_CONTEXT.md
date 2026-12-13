# NEXORA - Session Context Contract



## 1. Purpose



Maintain an isolated application session for each user and ensure consistent access to the correct resume and its associated results.



## 2. Contract Status



- Status: Draft

- Owner: Platform and Integration Lead

- Module-specific integration fields require final verification.



## 3. Proposed Core Fields



| Field | Type | Required | Description |
|---|---|---|---|
| session_id | string | Yes | Unique session identifier |
| resume_id | string or null | Yes | Active resume identifier |
| input_mode | string or null | Yes | Selected resume input mode |
| data_snapshot | string or null | Yes | Approved data snapshot identifier |
| processing_status | string | Yes | Current processing state |
| created_at | string | Yes | Session creation timestamp |
| updated_at | string | Yes | Last session update timestamp |
| expires_at | string | Yes | Session expiration timestamp |



## 4. Proposed Input Modes



- demo

- external

- null before resume selection



## 5. Proposed Processing States



- idle

- processing

- completed

- partial

- failed



## 6. Session Management Rules



- Each session must have a unique identifier.

- Session identifiers must be generated securely.

- All timestamps must use ISO 8601 format with UTC timezone.

- Results must remain associated with the correct session and resume.

- External resumes must not receive precomputed demo results.

- Starting a new session must invalidate previous session results.

- Expired sessions must not provide access to stored results.

- Unavailable results must not be represented as zero.



## 7. Privacy and Security



- Sensitive resume information must remain server-side.

- Raw resume text must not be stored in client-side cookies.

- Session identifiers must not contain personal information.

- Uploaded resumes and temporary results must be protected.

- Sensitive information must not appear in application logs.

- Session access must be validated before displaying results.



## 8. Pending Implementation Decisions



- Server-side session storage mechanism

- Session expiration duration

- Temporary file retention policy

- Module-specific result references

- Session reset and cleanup implementation



## 9. Required Tests



- Unique session identifier generation

- Session isolation

- Demo and external mode separation

- Invalid input mode rejection

- Invalid processing state rejection

- Expired session rejection

- New session reset

- Unauthorized result access prevention



