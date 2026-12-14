\# NEXORA - Security and Privacy



\## 1. Purpose



This document describes the implemented security

and privacy foundation of the NEXORA platform

and the remaining requirements for operational

component integration.



\## 2. Security Configuration



The central application configuration is located at:



app/config.py



Current security settings:

\- Secret key loaded from an environment variable.

\- Session lifetime of 7200 seconds.

\- HTTPOnly session cookies.

\- SameSite Lax cookie policy.

\- Debug mode disabled by default.

\- Testing mode disabled by default.



Secure cookies remain disabled for local HTTP

development and must be enabled when HTTPS

deployment is configured.



Secret keys must never be committed to Git.



\## 3. Session Management



Session management is implemented through:



\- app/shared/session\_store.py

\- app/shared/session\_manager.py

\- contracts/validators.py



The current implementation supports:



\- Random session identifiers.

\- Server-side SQLite session storage.

\- Session expiration.

\- Session context validation.

\- Session reset.

\- Separation of session records.

\- Protection of result routes.



Component-specific result ownership and readiness

checks remain required during integration.



\## 4. CSRF Protection



The session reset endpoint uses POST requests

and session-specific HMAC-based CSRF tokens.



Missing, invalid, or mismatched tokens are rejected.



Session reset removes the previous session record

and establishes a new session context.



Additional state-changing component routes must

receive appropriate CSRF protection during

operational integration.



\## 5. Security Response Headers



The shared security module is located at:



app/shared/security.py



Security headers are applied centrally through

the Flask application after-request mechanism.



Implemented response headers:



| Header | Value |

| --- | --- |

| X-Content-Type-Options | nosniff |

| X-Frame-Options | DENY |

| Referrer-Policy | no-referrer |

| Permissions-Policy | camera=(), microphone=(), geolocation=() |



These headers reduce MIME-sniffing, framing,

referrer disclosure, and unnecessary browser

permission risks.



\## 6. Response Cache Protection



Dynamic responses, redirects, and error responses

receive the following cache-control settings:



\- Cache-Control: no-store, no-cache, max-age=0, must-revalidate

\- Pragma: no-cache

\- Expires: 0



Successful static asset responses retain their

normal Flask caching behavior.



Personal information and session-owned results

must never be stored in the public static directory.



Cache-control headers do not guarantee removal

of previously saved or downloaded information.



\## 7. Temporary File Management



The temporary file management module is located at:



app/shared/temporary\_files.py



TemporaryFileManager provides:



\- Dedicated session directories.

\- Session identifier validation.

\- Random temporary filenames.

\- Filename and suffix validation.

\- Safe file path resolution.

\- Symbolic link and junction rejection.

\- Session-specific directory cleanup.



The designated storage location is:



instance/session\_uploads/



Temporary files must remain separate from

official research data and public static assets.



The current module provides storage utilities.

It is not yet connected to the operational

resume upload or session lifecycle.



\## 8. Session File Isolation



Temporary file operations are scoped to the

specified session directory.



The cleanup function removes the designated

session directory without intentionally

modifying other session directories or

research data outside the temporary storage root.



Session identifiers used for operational file

access must be obtained from validated server-side

session context rather than untrusted user input.



Storage utilities alone do not establish

authorization or ownership of uploaded files.



\## 9. Resume Upload Security Requirements



Before operational resume processing is enabled:



\- Define supported upload formats.

\- Enforce appropriate file size limits.

\- Validate file extensions and actual file content.

\- Reject malformed or unsupported files.

\- Avoid using original filenames as storage paths.

\- Prevent executable uploads.

\- Restrict access to session-owned files.

\- Handle parsing failures safely.

\- Prevent disclosure of personal resume information

&#x20; through logs or error responses.

\- Apply appropriate CSRF protection.



These requirements remain pending component

integration and verification.



\## 10. Data Retention and Cleanup



Session records currently expire after the

configured session lifetime.



A temporary file cleanup utility has been

implemented and tested using synthetic files.



Automatic file cleanup must still be integrated

with:



\- Session expiration.

\- Start New Session.

\- Failed or interrupted resume processing.

\- Abandoned temporary files.



Cleanup failures must be handled safely.



The final retention policy must be verified

before processing real user resumes.



\## 11. Research Data Protection



Official research datasets must remain separate

from user-uploaded resumes and temporary results.



Research data integrity is supported by the

SHA-256 manifest verification module:



app/shared/data\_integrity.py



Additional requirements:



\- Preserve approved research data files.

\- Restrict unauthorized data modification.

\- Do not expose research files through public URLs.

\- Do not commit personal resume data to Git.

\- Do not replace missing operational results

&#x20; with synthetic or fabricated information.



\## 12. Automated Testing



Security and privacy tests are located at:



tests/test\_security.py



The dedicated test suite contains 19 tests

covering:



\- Security response headers.

\- Dynamic response cache protection.

\- Static file handling.

\- Session cookie protection.

\- Temporary directory isolation.

\- Random filename generation.

\- Invalid path and identifier rejection.

\- Temporary file resolution.

\- Session-specific cleanup.

\- Linked storage path rejection.



Symbolic link and junction rejection tests

use simulated filesystem conditions.



The combined application regression suite

contains 93 reported passing automated tests.



Test evidence is stored at:



docs/SECURITY\_TEST\_RESULTS.txt



All dedicated security tests use synthetic

data and temporary storage.



\## 13. Remaining Security Requirements



Before final operational deployment:



\- Integrate secure resume upload validation.

\- Enforce session ownership of all results.

\- Integrate automatic temporary file cleanup.

\- Verify Windows case-insensitive path behavior.

\- Verify actual symbolic link and junction handling.

\- Prevent unsafe concurrent file operations.

\- Review filesystem access permissions.

\- Review Content Security Policy requirements.

\- Enable Secure cookies under HTTPS.

\- Configure HSTS where appropriate.

\- Review production server configuration.

\- Perform end-to-end security regression testing.



\## 14. Current Status and Limitations



The shared security and privacy foundation

has been implemented.



Security headers are connected to the central

Flask application.



Temporary file management utilities are

implemented but are not yet connected to

operational resume processing.



Final privacy enforcement, upload protection,

automatic cleanup, component authorization,

and deployment security remain pending.



The existing automated tests provide evidence

for the implemented functionality only.



They do not constitute a comprehensive

security audit or guarantee that the final

platform is free from vulnerabilities.

