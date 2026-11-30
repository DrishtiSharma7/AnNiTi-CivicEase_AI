# Profile answer understanding by language

> Failures are findings, not noise: each is a gap in the parser or the label. File them in defects/defect_log.csv.

## Acceptance gates

| metric | value | rule | pass |
|---|---|---|---|
| language_parse_accuracy | 0.972 | >= 0.8 | True |
| wrong_values | 0.000 | == 0 | True |

## By Language

| language | cases | accuracy | wrong_values | needless_reasks |
|---|---|---|---|---|
| en | 18 | 0.944 | 0 | 1 |
| hi | 18 | 1.000 | 0 | 0 |

## Failures

| case_id | field | utterance | language | expected | got | agree | wrong_value | asked_again_needlessly |
|---|---|---|---|---|---|---|---|---|
| L06 | age | sixty two | en | 62 | REASK | False | False | True |
