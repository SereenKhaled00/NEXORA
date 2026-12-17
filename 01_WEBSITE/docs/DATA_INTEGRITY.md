\# NEXORA - Data Integrity and Manifest Verification



\## 1. Purpose



The data integrity module verifies the integrity

of research data files before their operational

integration into the NEXORA platform.



The verification process must not modify the

original research datasets or validated outputs.



\## 2. Implementation



The shared verification module is located at:



app/shared/data\_integrity.py



Available functions:

\- calculate\_sha256

\- resolve\_safe\_path

\- load\_manifest

\- verify\_manifest



The implementation uses Python standard libraries

without additional external dependencies.



\## 3. Manifest Structure



The internal manifest format is JSON.



Required manifest fields:

\- data\_snapshot: Non-empty snapshot identifier.

\- files: Non-empty list of file entries.



Required file entry fields:

\- path: Relative file path within the data root.

\- sha256: Valid 64-character SHA-256 fingerprint.



File paths must use forward slashes.



Duplicate file paths are rejected, including

case-insensitive duplicates.



The internal JSON format is a platform integration

format and does not replace original team manifests.



\## 4. Verification Procedure



1\. Confirm that the data directory exists.

2\. Load the approved manifest.

3\. Validate the manifest structure.

4\. Validate each relative file path.

5\. Confirm that each listed file exists.

6\. Calculate its SHA-256 fingerprint.

7\. Compare the calculated and expected fingerprints.

8\. Produce a structured verification report.



Verification passes only when every listed file

has a matching SHA-256 fingerprint.



\## 5. Verification Statuses



| Status | Meaning |

| --- | --- |

| verified | File fingerprint matches |

| missing | Required file does not exist |

| hash\_mismatch | File fingerprint does not match |

| invalid\_file | Target is not a regular file |

| read\_error | File could not be read |



Invalid manifests and unsafe file paths raise

DataIntegrityError.



\## 6. Verification Report



The verification report contains:



\- data\_snapshot

\- total\_files

\- verified\_files

\- failed\_files

\- passed

\- results



Individual file results contain:



\- path

\- expected\_sha256

\- actual\_sha256

\- status



Unavailable fingerprints remain null.



\## 7. Security and Data Preservation



The module rejects unsafe relative paths,

including parent-directory traversal,

absolute paths, and invalid Windows file names.



Resolved file paths must remain within the

designated data root.



Files are read in chunks to reduce memory usage

when verifying large research datasets.



The verification process does not modify

the manifest or original data file contents.



The data directory and approved manifest must

be protected against unauthorized modification.



\## 8. Research Integrity Requirements



Official operational data must be obtained from

approved team packages.



Expected fingerprints must originate from

a trusted and independently approved reference.



A manifest must not be regenerated solely to

make modified or mismatched files pass verification.



Synthetic fixtures must remain separate from

official research data.



SHA-256 verification establishes file consistency

with a trusted reference. It does not independently

establish scientific validity or semantic accuracy.



Manifest verification covers listed files only.

Completeness of the required file inventory must

be confirmed separately during integration.



\## 9. Automated Testing



Automated tests are located at:



tests/test\_data\_integrity.py



The test suite contains 20 dedicated tests

covering file fingerprints, manifest validation,

safe paths, missing files, modified files,

read errors, and original data preservation.



The combined application regression suite

contains 74 reported passing automated tests.



Test evidence is stored at:



docs/DATA\_INTEGRITY\_TEST\_RESULTS.txt



All data integrity tests use synthetic files

and temporary directories.



\## 10. Integration Requirements



Before official operational integration:



\- Confirm the approved research data snapshot.

\- Receive the original team manifests.

\- Verify the required file inventory.

\- Preserve the original reference fingerprints.

\- Prepare the internal integration manifest.

\- Verify all required research data files.

\- Reject incomplete or mismatched snapshots.

\- Record the verification evidence.

\- Connect integrity verification to operational

&#x20; data loading and application readiness checks.



\## 11. Current Status and Limitations



The reusable data integrity verification module

and its automated tests have been implemented.



Official research data verification, final

manifest approval, and operational enforcement

remain pending until component integration.



The current implementation does not independently

authenticate the manifest, detect all unlisted files,

or prevent subsequent modification of verified files.



No official research files have been modified

or replaced during this development stage.

