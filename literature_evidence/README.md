# Literature evidence files

These files support the literature assessments of the review: the reference list analysed in Supplementary Note 1 and the coded entries of Tables 5–7. They are records about published studies, not synthetic computational data.

| File | Rows | Content |
| --- | --- | --- |
| `reference_metadata.csv` | 341 | One row per cited reference, with its publication type, year, application domain and the sections that cite it |
| `table5_fields_with_sources.csv` | 30 | Each entry of Table 5, with the place in the source that supports it |
| `table6_fields_with_sources.csv` | 39 | Each entry of Table 6, in the same form |
| `table7_fields_with_sources.csv` | 52 | Each entry of Table 7, in the same form |

## Columns

`reference_metadata.csv`

| Column | Meaning |
| --- | --- |
| `reference_number` | Number in the reference list of the revised manuscript |
| `reference_number_submitted` | Number in the submitted manuscript; `added in revision` marks the eleven references added in revision |
| `reference` | The reference as printed in the revised reference list |
| `publication_type` | Journal article, conference paper, preprint or technical report |
| `publication_year` | Year given in the reference |
| `application_domain` | One of six categories, assigned from the title, the abstract and the context of citation |
| `sections_citing` | Top-level manuscript sections that cite the reference, separated by semicolons |

`table5_fields_with_sources.csv`, `table6_fields_with_sources.csv`, `table7_fields_with_sources.csv`

| Column | Meaning |
| --- | --- |
| `table` | Table of the manuscript |
| `reference_number` | Number of the study in the reference list of the revised manuscript |
| `reference_number_submitted` | Number of the study in the submitted manuscript |
| `source_title` | Title of the source |
| `source_version_checked` | Version of the source that was read |
| `table_field` | Column of the table |
| `coded_value` | The entry as it stands in the revised table, with reference numbers of the revised manuscript |
| `source_location` | Page of the PDF of that version, with the section, figure or table; several locations are separated by ` \| ` |
| `supporting_quote` | Short verbatim excerpts that locate the supporting passage, separated by ` \| ` |

## Reading the files

- Page numbers count pages of the PDF of the version named in `source_version_checked`. They are not journal page numbers.
- Supplementary files of the sources were generally not consulted. `Full text: no physical test described` marks a search of the main text that found none.
- In Table 7, "None reported" and "Not stated" follow the definitions in the table caption.
- Supplementary Tables 1–4 are computed from `reference_metadata.csv`. One article published online in 2026 in a journal volume dated January 2027 carries the year 2027 here and is counted under 2026 in Supplementary Table 1.
- The files load as UTF-8 text, for example with `pandas.read_csv(path)`.
