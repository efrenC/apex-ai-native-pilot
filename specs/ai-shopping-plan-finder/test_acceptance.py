"""Acceptance tests generated from the approved stories. Do not edit by hand; regenerate."""

import pytest

@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s1_fully_served_address():
    'S1 Check availability at an address: Given an address in a fully served area; when the assistant calls check_availability; then Apex 300, Apex 500 and Apex Gig are returned with promo and regular prices.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s1_partially_served_address():
    'S1 Check availability at an address: Given an address where service tops out at 500 Mbps; when the assistant calls check_availability; then only Apex 300 and Apex 500 are returned.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s1_unserved_address():
    'S1 Check availability at an address: Given an address Apex does not serve; when the assistant calls check_availability; then status is not_served and demand is logged by ZIP.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s2_family_wfh_gets_500():
    'S2 Recommend the best-fit plan: Given 4 people working from home at a fully served address; when recommend_plan is called; then Apex 500 is recommended with the reason.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s2_gig_unavailable_downgrade():
    'S2 Recommend the best-fit plan: Given a gaming household where Gig is not offered; when recommend_plan is called; then Apex 500 is recommended and the reply says Gig is unavailable.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s2_promo_end_cost():
    'S2 Recommend the best-fit plan: Given any recommendation; when pricing is returned; then the 24-month cost includes 12 promo months and 12 regular months.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s3_mobile_with_internet():
    'S3 Add Apex Mobile lines: Given a recommendation with 2 mobile lines; when pricing is returned; then mobile adds $60 per month.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s3_mobile_without_internet_rejected():
    'S3 Add Apex Mobile lines: Given a request for mobile only; when the assistant asks; then the reply states mobile requires Apex internet.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s4_handoff_link_no_pii():
    'S4 Hand off to Apex checkout: Given an eligible plan; when start_checkout is called; then a checkout URL is returned that contains no raw address.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s4_ineligible_plan_blocked():
    'S4 Hand off to Apex checkout: Given Apex Gig at a 500-max address; when start_checkout is called; then status is plan_not_available.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s5_funnel_counts():
    'S5 Weekly AI-shopper insights: Given a week of events; when the report runs; then it shows unique addresses, recommendations, hand-offs and the hand-off rate.'
    raise NotImplementedError


@pytest.mark.xfail(reason="Not implemented yet", strict=False)
def test_s5_channel_split():
    'S5 Weekly AI-shopper insights: Given events from several assistants; when the report runs; then lookups are split by assistant channel.'
    raise NotImplementedError

