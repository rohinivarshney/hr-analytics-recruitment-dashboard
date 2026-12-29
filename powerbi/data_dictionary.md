# Power BI data dictionary

Import `data/recruitment_data.csv` and name the table **Recruitment**.

| Column | Meaning |
|---|---|
| requisition_id | Unique fictional requisition identifier |
| opened_date / closed_date | Requisition open and close dates |
| department / job_title | Hiring department and role |
| recruiter | Recruiter assigned to the requisition |
| location | Hiring location or Remote |
| source_channel | Candidate sourcing channel |
| status | Open, In Progress, Hired, On Hold or Closed |
| candidates_sourced | Aggregate number sourced |
| screened | Aggregate number screened |
| interviews | Aggregate number interviewed |
| offers | Aggregate offers extended |
| hires | Aggregate hires attributed to the requisition |
| time_to_fill_days | Days to fill; zero when not filled |
| salary_lpa | Illustrative annual salary in lakh INR |

## Suggested report pages
1. Executive overview: cards for requisitions, hires, offers and average time-to-fill; monthly trend.
2. Funnel: sourced → screened → interviews → offers → hires.
3. Sourcing: hires and sourced volume by channel.
4. Recruiter scorecard: requisitions, hires and average time-to-fill.

DAX starter measures are in `dax_measures.dax`. Check definitions against your organization's reporting policy before using real data.
