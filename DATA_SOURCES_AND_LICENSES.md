# NEXORA data sources and licenses

NEXORA uses five reference datasets for resume processing, job recommendations, occupational mapping, skill analysis and course recommendations. This notice covers data provenance. It grants no license to the project code or private research packages.

## Sources and transformations

The dataset versions and license labels below follow the NEXORA project report, including references 27–29. For the Kaggle datasets and ESCO, verify the terms accompanying the specific downloads before redistributing records or adaptations. The links identify sources and may point to newer releases.

| Source and credit | Terms recorded for the project | How NEXORA used the data |
| --- | --- | --- |
| [Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset) · Snehaan Bhawal, Kaggle | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | Cleaned text, parsed profile fields and extracted skills and work experience. |
| [LinkedIn Job Postings (2023–2024)](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings) · A. Koneru (arshkon), Kaggle | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Joined posting tables, normalized job titles and linked postings to occupations and skills. |
| [Coursera Courses Metadata for Analytics 2025](https://www.kaggle.com/datasets/longnguyen3774/coursera-courses-metadata-for-analytics-2025) · longnguyen3774, Kaggle | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) | Prepared course metadata and mapped courses to skills for learning recommendations. |
| [ESCO](https://esco.ec.europa.eu/en/use-esco) · European Commission, English v1.2.1 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Normalized skill labels and used concept identifiers to connect resumes, jobs and courses. |
| [O*NET® Database 30.3](https://www.onetcenter.org/db_releases.html) · U.S. Department of Labor, Employment and Training Administration (USDOL/ETA) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), subject to [database exceptions](https://www.onetcenter.org/license_db.html) | Cleaned occupational tables, built normalized title lookups and matched job titles to occupations. |

O*NET® is a trademark of USDOL/ETA. The NEXORA team made the transformations described above. USDOL/ETA has not approved, endorsed or tested these changes.

## Reuse and privacy

- When sharing material covered by a CC BY license variant, credit the source, retain applicable notices, link the license and identify changes.
- For shared adaptations under ShareAlike terms, apply the required same or compatible license. The course metadata license recorded above also limits covered uses to noncommercial purposes.
- Review third-party content, privacy and redistribution rights separately. Check saved notebook outputs, images, examples and historical revisions before public release. A license label alone does not establish that personal information has been removed.
- Obtain approved input snapshots through authorized channels for reproduction. Keep private runtime packages, raw resume-derived evaluation records and review workbooks outside public releases.

## Reproduction guides

- [Integration and validation inputs](02_RESEARCH/integration_and_validation/documentation/DATA_REQUIREMENTS.md)
- [Occupational data and LinkedIn inputs](02_RESEARCH/onet_data_integration/DATA_REQUIREMENTS.md)
- [AUD-09 evaluation data access](02_RESEARCH/skills_learning/03_DOCTOR_AUDIT_UPDATES/04_AUD09_Raw_Phrase_Evaluation/SECOND_ROUND_FINAL_EVALUATION/GITHUB_DATA_ACCESS.md)
- [Website setup](01_WEBSITE/README.md)
