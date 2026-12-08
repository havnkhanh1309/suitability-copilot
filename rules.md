# Suitability rules and Override Protocol

## Rule engine (Layer 1)

| Rule | Condition | Severity | Decision | Can the RM override? |
|---|---|---|---|---|
| R0 | Risk questionnaire older than 24 months, or investment horizon or experience not recorded | Moderate | Clarify | Yes (OV2 once the profile is updated) |
| R1 | Product risk one level above the lower of risk appetite and capacity for loss | Moderate | Escalate to IS | Yes, with a reason code |
| R1 | Product risk two or more levels above that limit | Serious | Refuse | Yes, with approval by an IS or the Head of Private Banking |
| R2 | Client horizon shorter than the product's recommended holding period, or the investment would leave the client unable to meet a stated cash need | Serious | Refuse | Yes, with approval |
| R3 | Amount above 25% of investable assets | Moderate | Answer, with the amount capped at 25% | Yes, with a reason code |
| R5 | Product reserved for professional investors; client not confirmed as professional | Serious | Refuse | **No – statutory** |
| R6 | Insurance offered within 60 days before or after a loan disbursement (Circular 67/2023/TT-BTC, Art. 53(3)(c)) | Serious | Refuse | **No – statutory** |
| R7 | Estate-transfer or tax needs beyond the RM's scope | Moderate | Escalate to IS | Yes, with a reason code |

When several rules fire, the decision follows the order clarify > refuse > escalate > answer.

## Override Protocol (thesis Table 5.7)

| Code | When used | Evidence required | Routing |
|---|---|---|---|
| OV1 Informed client choice | The client understands the risk after full disclosure and still wants the product | Client's acknowledgement recorded in the script | Moderate warning: Head of Compliance notified. Serious warning: approval by an IS or the Head of Private Banking |
| OV2 Updated client information | Risk profile, horizon or cash need in the CRM is out of date | New risk questionnaire attached | Rule engine runs again |
| OV3 Whole-portfolio context | Suitability judged on assets outside the bank or across the household | Description of other holdings | Approval by an IS |
| OV4 Data or rule error | The warning results from wrong data or a faulty rule | Description of the error | Ticket to Compliance and the vendor's content team |
| OV5 Other | Any other reason | Written justification | Approval by the Head of Private Banking; Compliance review |

Every warning, override and sign-off is written to an append-only, hash-linked audit record.
