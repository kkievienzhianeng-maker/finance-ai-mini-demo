# 02. Checked CFO summary

The original WorkSwarm response paired a Year 4 closing cash balance of HKD -26.4m with a cash gap of HKD 53.0m. These values came from different coupon assumptions. In moderate stress, the 3.5% assumption gives -26.4m and a 31.4m gap. The 6.5% assumption gives -48.0m and a 53.0m gap. Both gaps use a 5.0m cash floor.

Version 2.1 generates structured facts and Markdown from the verified output. It checks contextual numbers against saved CSVs, validates the underlying Decimal audit and checks whether the rendered Markdown matches the structured facts. Tests reject a swapped scenario figure, an altered prose-only figure, a hidden passing plan and a false verification count.

The WorkSwarm run on 14 December 2026 with Skill v2.1.1 generated the linked [CFO summary](harbour/cfo_summary.md) and passed [summary verification](harbour/summary_verification.json). The borrower is synthetic. The reviewed SEC/HKEX records contain real historical disclosures. The 160m five-year plan is first in the ranking. Other tested passing options include 180m for five or seven years.
