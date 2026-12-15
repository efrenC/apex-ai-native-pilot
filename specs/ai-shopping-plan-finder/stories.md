# Stories: Apex Plan Finder for AI shopping assistants

## S1: Check availability at an address  (2d)
As a shopper using an AI assistant, I want to know which Apex plans I can get at my address, so that I only consider plans I can actually buy.
Standards: AP-2, AP-3, SD-1, TS-3

- **fully_served_address**: Given an address in a fully served area; when the assistant calls check_availability; then Apex 300, Apex 500 and Apex Gig are returned with promo and regular prices.
- **partially_served_address**: Given an address where service tops out at 500 Mbps; when the assistant calls check_availability; then only Apex 300 and Apex 500 are returned.
- **unserved_address**: Given an address Apex does not serve; when the assistant calls check_availability; then status is not_served and demand is logged by ZIP.

## S2: Recommend the best-fit plan  (2d)
As a shopper, I want a recommendation that fits my household, so that I don't overpay or under-buy.
Standards: SD-5, SD-6, TS-3

- **family_wfh_gets_500**: Given 4 people working from home at a fully served address; when recommend_plan is called; then Apex 500 is recommended with the reason.
- **gig_unavailable_downgrade**: Given a gaming household where Gig is not offered; when recommend_plan is called; then Apex 500 is recommended and the reply says Gig is unavailable.
- **promo_end_cost**: Given any recommendation; when pricing is returned; then the 24-month cost includes 12 promo months and 12 regular months.

## S3: Add Apex Mobile lines  (1d)
As a shopper, I want to add phone lines with my internet, so that I get one bill and a lower total.
Standards: SD-5, TS-3

- **mobile_with_internet**: Given a recommendation with 2 mobile lines; when pricing is returned; then mobile adds $60 per month.
- **mobile_without_internet_rejected**: Given a request for mobile only; when the assistant asks; then the reply states mobile requires Apex internet.

## S4: Hand off to Apex checkout  (1d)
As a shopper, I want to continue to buy on Apex's site, so that I can finish identity, install date and disclosures.
Standards: AP-2, SD-1

- **handoff_link_no_pii**: Given an eligible plan; when start_checkout is called; then a checkout URL is returned that contains no raw address.
- **ineligible_plan_blocked**: Given Apex Gig at a 500-max address; when start_checkout is called; then status is plan_not_available.

## S5: Weekly AI-shopper insights  (2d)
As a Digital Sales lead, I want a weekly report of lookups, recommendations, hand-offs and unserved demand, so that I can prove whether AI channels drive sales.
Standards: AP-5, SD-1

- **funnel_counts**: Given a week of events; when the report runs; then it shows unique addresses, recommendations, hand-offs and the hand-off rate.
- **channel_split**: Given events from several assistants; when the report runs; then lookups are split by assistant channel.
