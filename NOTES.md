# Implementation notes
- Fixed city normalization to handle whitespace, case, and the supplied aliases.
- Fixed experience parsing to use the lowest numeric value in a range.
- Fixed duplicate detection to compare company/title/city case-insensitively and ignore common URL tracking parameters.
- Added search filters for normalized city, case-insensitive title text, and fresher eligibility.
- Results are sorted newest-first using the ISO `posted_on` date.
- Added a dependency-free HTTP endpoint at `GET /jobs` using Python's standard library.
- Kept the supplied tests unchanged; no files were thrown away.
