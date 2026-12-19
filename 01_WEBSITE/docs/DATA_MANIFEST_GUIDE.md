\# NEXORA - Data Manifest Guide



\## Purpose



Verify the integrity of approved operational and reference

data required by the integrated application.



\## Template



docs/templates/data\_manifest.template.json



The template is intentionally incomplete and must not

be used as an approved operational manifest.



\## Preparation



\- Obtain the approved data snapshot identifier.

\- Collect the required files from component owners.

\- Verify their sources, versions, and access restrictions.

\- Obtain expected SHA-256 fingerprints independently.

\- Record file paths relative to the selected data root.

\- Keep sensitive operational files outside Git tracking.



\## Verification



From the website directory, run:



python verify\_data.py --data-root data --manifest data/approved\_manifest.json



This example requires an actual approved manifest.



\## Results



\- Exit code 0: All listed files match their expected hashes.

\- Exit code 1: Integrity validation failed.



Missing files, modified files, invalid manifests, and unsafe

relative paths must be resolved before integration approval.



\## Limitations



Hash verification establishes file integrity against

the supplied expected fingerprints.



It does not independently establish scientific correctness,

data version compatibility, or the completeness of the

required operational dataset.



Additional manifest metadata supports manual review.

The current integrity verifier checks paths and SHA-256.



\## Approval



No operational data snapshot is currently approved

by this template or guide alone.

